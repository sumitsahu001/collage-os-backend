import express from 'express';
import mongoose from 'mongoose';
import Review from '../models/Review.js';
import College from '../models/College.js';
import { GoogleGenAI } from '@google/genai';

const router = express.Router();

// Initialize Gemini SDK if available
let aiClient = null;
if (process.env.GEMINI_API_KEY) {
  try {
    aiClient = new GoogleGenAI({ apiKey: process.env.GEMINI_API_KEY });
  } catch (error) {
    console.error('Failed to initialize Google GenAI SDK in reviews:', error);
  }
}

// GET /api/colleges/:id/reviews - Fetch reviews for a campus
router.get('/:id/reviews', async (req, res) => {
  try {
    const { id } = req.params;
    if (!mongoose.Types.ObjectId.isValid(id)) {
      return res.status(400).json({ error: 'Invalid College ID format' });
    }

    const reviews = await Review.find({ collegeId: id }).sort({ createdAt: -1 });
    res.json(reviews);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// POST /api/colleges/:id/reviews - Submit review and recalculate averages
router.post('/:id/reviews', async (req, res) => {
  try {
    const { id } = req.params;
    const { studentName, rating, reviewText, vibeRatings } = req.body;

    if (!mongoose.Types.ObjectId.isValid(id)) {
      return res.status(400).json({ error: 'Invalid College ID format' });
    }

    // 1. Create the new review
    const newReview = new Review({
      collegeId: id,
      studentName: studentName || 'Anonymous Student',
      rating,
      reviewText,
      vibeRatings: vibeRatings || {}
    });

    await newReview.save();

    // 2. Perform AI moderation check (flag spam)
    let isFlagged = false;
    let moderationReason = '';
    
    if (aiClient && reviewText) {
      try {
        const prompt = `Inspect the following student review for college discovery app. Flag it as "SPAM" or "APPROPRIATE". If there are highly abusive words, gibberish characters, or explicit promotional ads, flag as SPAM. Otherwise flag as APPROPRIATE.\n\nReview: "${reviewText}"\n\nReturn EXACTLY one word: SPAM or APPROPRIATE.`;
        const aiResponse = await aiClient.models.generateContent({
          model: 'gemini-2.5-flash',
          contents: prompt
        });
        const moderationResult = aiResponse.text?.trim().toUpperCase();
        if (moderationResult?.includes('SPAM')) {
          isFlagged = true;
          moderationReason = 'Gemini AI flagged this review as potential spam or toxic content.';
        }
      } catch (aiError) {
        console.error('AI Moderation failed:', aiError);
      }
    }

    // 3. Recalculate College stats: overallRating and vibeScores averages
    const allReviews = await Review.find({ collegeId: id });
    const totalReviews = allReviews.length;

    if (totalReviews > 0) {
      let ratingSum = 0;
      let chillSum = 0, academicSum = 0, sportsSum = 0, aestheticsSum = 0, partySum = 0;
      let chillCount = 0, academicCount = 0, sportsCount = 0, aestheticsCount = 0, partyCount = 0;

      allReviews.forEach(r => {
        ratingSum += r.rating;
        
        if (r.vibeRatings) {
          if (r.vibeRatings.chill !== undefined) { chillSum += r.vibeRatings.chill; chillCount++; }
          if (r.vibeRatings.academicPressure !== undefined) { academicSum += r.vibeRatings.academicPressure; academicCount++; }
          if (r.vibeRatings.sportsCulture !== undefined) { sportsSum += r.vibeRatings.sportsCulture; sportsCount++; }
          if (r.vibeRatings.campusAesthetics !== undefined) { aestheticsSum += r.vibeRatings.campusAesthetics; aestheticsCount++; }
          if (r.vibeRatings.partyScene !== undefined) { partySum += r.vibeRatings.partyScene; partyCount++; }
        }
      });

      const updatedOverallRating = parseFloat((ratingSum / totalReviews).toFixed(1));
      
      const updatedVibeScores = {
        chill: chillCount > 0 ? parseFloat((chillSum / chillCount).toFixed(1)) : 3.0,
        academicPressure: academicCount > 0 ? parseFloat((academicSum / academicCount).toFixed(1)) : 3.0,
        sportsCulture: sportsCount > 0 ? parseFloat((sportsSum / sportsCount).toFixed(1)) : 3.0,
        campusAesthetics: aestheticsCount > 0 ? parseFloat((aestheticsSum / aestheticsCount).toFixed(1)) : 3.0,
        partyScene: partyCount > 0 ? parseFloat((partySum / partyCount).toFixed(1)) : 3.0
      };

      await College.findByIdAndUpdate(id, {
        overallRating: updatedOverallRating,
        vibeScores: updatedVibeScores
      });
    }

    res.status(201).json({
      success: true,
      review: newReview,
      aiStatus: {
        flagged: isFlagged,
        reason: moderationReason
      }
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

export default router;
