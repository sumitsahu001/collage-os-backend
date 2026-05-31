import express from 'express';
import College from '../models/College.js';
import { GoogleGenAI } from '@google/genai';

const router = express.Router();

let aiClient = null;
if (process.env.GEMINI_API_KEY) {
  try {
    aiClient = new GoogleGenAI({ apiKey: process.env.GEMINI_API_KEY });
  } catch (error) {
    console.error('Failed to initialize Google GenAI SDK in AI routes:', error);
  }
}

// POST /api/ai/match - Quiz matching logic
router.post('/match', async (req, res) => {
  try {
    const { stream, budget, goal, attendance, hostel } = req.body;

    // Fetch all colleges in database to send as context
    const colleges = await College.find({});
    
    if (colleges.length === 0) {
      return res.status(400).json({ error: 'No colleges in database to match from.' });
    }

    const serializedColleges = colleges.map(c => ({
      name: c.name,
      acronym: c.acronym,
      avgPackage: c.avgPackage,
      fees: c.fees,
      admissionStatus: c.admissionStatus,
      naacGrade: c.naacGrade,
      vibeScores: c.vibeScores
    }));

    if (!aiClient) {
      // Return fallback/mock matches if Gemini key is missing
      const mockMatches = colleges.slice(0, 3).map((c, index) => {
        const pct = [95, 82, 60][index] || 70;
        let reason = '';
        if (c.acronym.includes('MANIT')) {
          reason = `Bhai direct boloon to yahan placements solid hain, fees bhi normal hai. Par attendance ka scene chill hai to gaming aur coding dono sorted hai!`;
        } else if (c.acronym.includes('LNCT')) {
          reason = `Bhai agar strict discipline pasand hai to theek hai. Attendance 75% compulsory hai, nahi to debar kar dete hain. Par package software companies me lag jata hai.`;
        } else {
          reason = `Bhai placement average hai, par campus aesthetics and vibes me koi shikayat nahi milegi. College life enjoy karne ke liye badhiya scene hai.`;
        }
        return {
          acronym: c.acronym,
          percentage: pct,
          reasoning: reason
        };
      });
      return res.json({ matches: mockMatches });
    }

    const prompt = `
      You are a brutally honest 4th-year student in Bhopal matching a fresher to the best college.
      Given the student preferences and the list of available colleges in Bhopal, recommend the top 3 best matching colleges.
      
      User Preferences:
      - Stream interest: ${stream}
      - Budget: ${budget}
      - Primary Goal: ${goal}
      - Attendance Preference: ${attendance}
      - Hostel required?: ${hostel}

      Bhopal Colleges Context:
      ${JSON.stringify(serializedColleges, null, 2)}

      Please return a JSON response matching this structure:
      {
        "matches": [
          {
            "acronym": "Acronym of recommended college (must match one of the colleges in Bhopal context)",
            "percentage": 95, // Integer match percentage
            "reasoning": "Reason in humorous Hinglish (casual senior slang like 'Bhai', 'Scene sorted hai', 'Lafda', 'Jugaad') explaining the match reality."
          }
        ]
      }
    `;

    const aiResponse = await aiClient.models.generateContent({
      model: 'gemini-2.5-flash',
      contents: prompt,
      config: {
        responseMimeType: "application/json"
      }
    });

    try {
      const matchResult = JSON.parse(aiResponse.text);
      res.json(matchResult);
    } catch (parseError) {
      res.status(500).json({ error: "Failed to parse AI output: " + aiResponse.text });
    }

  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// POST /api/ai/chat - Brutally honest Hinglish senior chatbot
router.post('/chat', async (req, res) => {
  try {
    const { messages } = req.body;
    if (!messages || messages.length === 0) {
      return res.status(400).json({ error: 'Conversation history is empty.' });
    }

    const latestMessage = messages[messages.length - 1].content;
    const history = messages.slice(0, -1).map(m => `${m.role === 'user' ? 'Fresher' : 'Senior'}: ${m.content}`).join('\n');

    // Fetch colleges details to provide context
    const colleges = await College.find({});
    const collegeContext = colleges.map(c => `${c.acronym}: Avg Package ${c.avgPackage}, Fees ${c.fees}, NAAC ${c.naacGrade}, Admission ${c.admissionStatus}.`).join('\n');

    if (!aiClient) {
      return res.json({
        response: `Bhai, backend me GEMINI_API_KEY missing hai. Setup karle pehle, tabhi original 4th-year senior reply de payega! Waise overall MANIT me padhai check badhiya hai, aur LNCT me attendance strict hai. RKDF me chill scenes hain.`
      });
    }

    const systemInstruction = `
      You are a brutally honest 4th-year college senior in Bhopal helping a fresher who wants to join a BTech/MCA college.
      Speak in casual Bhopal college Hinglish, using slang like 'Bhai', 'Jugaad', 'Scene kya hai', 'Panga', 'Lafda', 'Chill hai', 'Kat jayega', 'Placements scene'.
      Do not copy brochure summaries. Give the actual ground reality (attendance checks, fine structures, placement tracking, canteen scenes).
      
      Here is context about colleges in Bhopal:
      ${collegeContext}
    `;

    const prompt = `
      Conversation History:
      ${history}
      
      Fresher's new query: "${latestMessage}"
      
      Senior Response:
    `;

    const aiResponse = await aiClient.models.generateContent({
      model: 'gemini-2.5-pro',
      contents: prompt,
      config: {
        systemInstruction: systemInstruction
      }
    });

    res.json({ response: aiResponse.text || "Bhai, dimag me dahi ho gaya. Dobara pooch." });

  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

export default router;
