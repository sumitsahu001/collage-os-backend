import express from 'express';
import mongoose from 'mongoose';
import cors from 'cors';
import dotenv from 'dotenv';

// Import routers
import collegeRouter from './routes/colleges.js';
import reviewRouter from './routes/reviews.js';
import aiRouter from './routes/ai.js';
import scraperRouter from './routes/scraper.js';

dotenv.config();

const app = express();
const PORT = process.env.PORT || 5000;

// Middleware
app.use(cors());
app.use(express.json());

// Connect to MongoDB
const MONGODB_URI = process.env.MONGODB_URI || 'mongodb://127.0.0.1:27017/collegeos_bhopal';
console.log(`Connecting to MongoDB at: ${MONGODB_URI}`);
mongoose.connect(MONGODB_URI)
  .then(() => console.log('MongoDB connection established successfully.'))
  .catch(err => console.error('MongoDB connection error:', err));

// Register routes
app.use('/api/colleges', collegeRouter);
app.use('/api/colleges', reviewRouter); // Nest reviews under /api/colleges/:id/reviews
app.use('/api/ai', aiRouter);
app.use('/api/scraper', scraperRouter);

// Health Check
app.get('/', (req, res) => {
  res.json({
    status: 'online',
    app: 'CollegeOS Bhopal Express API Gateway',
    version: '1.0.0'
  });
});

// Start Server
app.listen(PORT, () => {
  console.log(`Server is running on port ${PORT} in ${process.env.NODE_ENV || 'development'} mode.`);
});
