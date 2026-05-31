import mongoose from 'mongoose';

const reviewSchema = new mongoose.Schema({
  collegeId: { 
    type: mongoose.Schema.Types.ObjectId, 
    ref: 'College', 
    required: true 
  },
  studentName: { type: String, default: 'Anonymous Student' },
  rating: { type: Number, required: true, min: 1, max: 5 },
  reviewText: { type: String, required: true },
  vibeRatings: {
    chill: { type: Number, min: 1, max: 5 },
    academicPressure: { type: Number, min: 1, max: 5 },
    sportsCulture: { type: Number, min: 1, max: 5 },
    campusAesthetics: { type: Number, min: 1, max: 5 },
    partyScene: { type: Number, min: 1, max: 5 }
  }
}, { timestamps: true });

const Review = mongoose.model('Review', reviewSchema);
export default Review;
