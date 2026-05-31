import express from 'express';
import mongoose from 'mongoose';
import College from '../models/College.js';

const router = express.Router();

// GET /api/colleges - Fetch colleges with filters & sorting
router.get('/', async (req, res) => {
  try {
    const { stream, minRating, search, sortBy } = req.query;
    
    let filter = {};
    
    // Simple filter by name or acronym search
    if (search) {
      filter.$or = [
        { name: { $regex: search, $options: 'i' } },
        { acronym: { $regex: search, $options: 'i' } }
      ];
    }
    
    // Filters based on stream/stream preference can be added here
    if (minRating) {
      filter.overallRating = { $gte: parseFloat(minRating) };
    }

    let query = College.find(filter);

    // Sorting
    if (sortBy === 'trending') {
      query = query.sort({ views: -1 });
    } else if (sortBy === 'rating') {
      query = query.sort({ overallRating: -1 });
    } else if (sortBy === 'vibe') {
      // Sort by combined vibe scores (chill + partyScene + sportsCulture)
      query = query.sort({ 
        'vibeScores.chill': -1, 
        'vibeScores.partyScene': -1 
      });
    } else {
      // Default sorting by rating
      query = query.sort({ overallRating: -1 });
    }

    const colleges = await query.exec();
    res.json(colleges);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// GET /api/colleges/:id - Fetch details for a single campus
router.get('/:id', async (req, res) => {
  try {
    const { id } = req.params;
    if (!mongoose.Types.ObjectId.isValid(id)) {
      return res.status(400).json({ error: 'Invalid College ID format' });
    }

    const college = await College.findById(id);
    if (!college) {
      return res.status(404).json({ error: 'College not found' });
    }

    res.json(college);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// POST /api/colleges/:id/view - Increment views
router.post('/:id/view', async (req, res) => {
  try {
    const { id } = req.params;
    if (!mongoose.Types.ObjectId.isValid(id)) {
      return res.status(400).json({ error: 'Invalid College ID format' });
    }

    const college = await College.findByIdAndUpdate(
      id,
      { $inc: { views: 1 } },
      { new: true }
    );

    if (!college) {
      return res.status(404).json({ error: 'College not found' });
    }

    res.json({ success: true, views: college.views });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

export default router;
