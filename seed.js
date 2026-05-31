import mongoose from 'mongoose';
import dotenv from 'dotenv';
import College from './models/College.js';

dotenv.config();

const MONGODB_URI = process.env.MONGODB_URI || 'mongodb://127.0.0.1:27017/collegeos_bhopal';

const mockColleges = [
  {
    name: "Maulana Azad National Institute of Technology",
    acronym: "MANIT Bhopal",
    description: "A premier public technical university (NIT) located in Bhopal. Featuring a massive 650-acre green campus, excellent coding/hackathon culture, and the famous Gigahertz & Maffick festivals.",
    location: "Link Road Number 3, Bhopal, MP 462003",
    establishedYear: 1960,
    website: "https://www.manit.ac.in",
    naacGrade: "A",
    avgPackage: "15.6 LPA",
    fees: "1.2 Lakhs/year",
    admissionStatus: "OPEN",
    views: 3420,
    overallRating: 4.5,
    vibeScores: {
      chill: 4.5,
      academicPressure: 3.2,
      sportsCulture: 4.6,
      campusAesthetics: 4.0,
      partyScene: 4.2
    }
  },
  {
    name: "Lakshmi Narain College of Technology",
    acronym: "LNCT Bhopal",
    description: "The biggest private engineering group in Madhya Pradesh. Known for disciplined attendance tracking, heavy coding labs, and high placement volumes in mass recruitment IT service firms.",
    location: "Kalchuri Nagar, Raisen Road, Bhopal, MP 462021",
    establishedYear: 1994,
    website: "https://www.lnct.ac.in",
    naacGrade: "A",
    avgPackage: "5.5 LPA",
    fees: "1.1 Lakhs/year",
    admissionStatus: "OPEN",
    views: 2980,
    overallRating: 3.8,
    vibeScores: {
      chill: 2.1,
      academicPressure: 4.6,
      sportsCulture: 3.2,
      campusAesthetics: 3.5,
      partyScene: 1.8
    }
  },
  {
    name: "Oriental Institute of Science and Technology",
    acronym: "Oriental Bhopal",
    description: "A well-established private college with large alumni network in IT services. Features moderate campus discipline, clean infrastructure, and active technical student clubs.",
    location: "Opposite Patel Nagar, Raisen Road, Bhopal, MP 462021",
    establishedYear: 1995,
    website: "https://oistbhopal.ac.in",
    naacGrade: "B+",
    avgPackage: "4.8 LPA",
    fees: "95k/year",
    admissionStatus: "CLOSING SOON",
    views: 1540,
    overallRating: 3.5,
    vibeScores: {
      chill: 3.2,
      academicPressure: 3.8,
      sportsCulture: 3.0,
      campusAesthetics: 3.4,
      partyScene: 2.5
    }
  },
  {
    name: "Technocrats Institute of Technology",
    acronym: "TIT Bhopal",
    description: "Prominent private college with a massive campus architecture resembling high palaces. Highly active in hosting regional placement drives and strict rules on first-year semesters.",
    location: "Anand Nagar, Raisen Road, Bhopal, MP 462021",
    establishedYear: 1999,
    website: "http://technocratsgroup.edu.in",
    naacGrade: "B",
    avgPackage: "4.2 LPA",
    fees: "90k/year",
    admissionStatus: "OPEN",
    views: 1120,
    overallRating: 3.2,
    vibeScores: {
      chill: 2.8,
      academicPressure: 4.1,
      sportsCulture: 2.8,
      campusAesthetics: 3.8,
      partyScene: 2.2
    }
  },
  {
    name: "RKDF Institute of Science & Technology",
    acronym: "RKDF Bhopal",
    description: "Private university providing engineering courses with a very relaxed attendance compliance. Suited for students preparing for external exams or startup side projects.",
    location: "Hoshangabad Road, Misrod, Bhopal, MP 462026",
    establishedYear: 1995,
    website: "http://www.rkdf.ac.in",
    naacGrade: "C",
    avgPackage: "3.0 LPA",
    fees: "70k/year",
    admissionStatus: "CLOSED",
    views: 890,
    overallRating: 2.8,
    vibeScores: {
      chill: 4.8,
      academicPressure: 1.8,
      sportsCulture: 2.5,
      campusAesthetics: 2.8,
      partyScene: 3.0
    }
  }
];

const seedDB = async () => {
  try {
    await mongoose.connect(MONGODB_URI);
    console.log("Connected to MongoDB for seeding...");

    // Clear existing data
    await College.deleteMany({});
    console.log("Cleared existing colleges from database.");

    // Insert new data
    const inserted = await College.insertMany(mockColleges);
    console.log(`Successfully seeded ${inserted.length} Bhopal colleges!`);

    await mongoose.connection.close();
    console.log("Database connection closed.");
  } catch (error) {
    console.error("Seeding error:", error);
    process.exit(1);
  }
};

seedDB();
