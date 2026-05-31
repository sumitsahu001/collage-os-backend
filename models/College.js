import mongoose from 'mongoose';

const vibeScoresSchema = new mongoose.Schema({
  chill: { type: Number, default: 3.0, min: 1.0, max: 5.0 },
  academicPressure: { type: Number, default: 3.0, min: 1.0, max: 5.0 },
  sportsCulture: { type: Number, default: 3.0, min: 1.0, max: 5.0 },
  campusAesthetics: { type: Number, default: 3.0, min: 1.0, max: 5.0 },
  partyScene: { type: Number, default: 3.0, min: 1.0, max: 5.0 }
}, { _id: false });

const collegeSchema = new mongoose.Schema({
  name: { type: String, required: true },
  acronym: { type: String, required: true },
  description: { type: String },
  location: { type: String },
  establishedYear: { type: Number },
  website: { type: String },
  naacGrade: { type: String, default: 'N/A' },
  avgPackage: { type: String, default: 'N/A' },
  fees: { type: String, default: 'N/A' },
  admissionStatus: { 
    type: String, 
    enum: ['OPEN', 'CLOSING SOON', 'CLOSED'], 
    default: 'OPEN' 
  },
  views: { type: Number, default: 0 },
  overallRating: { type: Number, default: 0.0 },
  vibeScores: {
    type: vibeScoresSchema,
    default: () => ({})
  }
}, { timestamps: true });

const College = mongoose.model('College', collegeSchema);
export default College;
