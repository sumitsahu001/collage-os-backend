import express from 'express';
import axios from 'axios';
import * as cheerio from 'cheerio';

const router = express.Router();

// POST /api/scraper/scrape - Scrape website metadata
router.post('/scrape', async (req, res) => {
  try {
    const { url } = req.body;
    if (!url) {
      return res.status(400).json({ error: 'URL parameter is required.' });
    }

    if (!url.startsWith('http://') && !url.startsWith('https://')) {
      return res.status(400).json({ error: 'Invalid URL. Must start with http:// or https://' });
    }

    const response = await axios.get(url, {
      headers: {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
      },
      timeout: 10000
    });

    const $ = cheerio.load(response.data);

    // Extract page metadata
    const title = $('title').text().trim() || '';
    const description = $('meta[name="description"]').attr('content')?.trim() || '';
    
    // Extract H1 and H2 tags
    const h1Tags = [];
    $('h1').each((_, el) => {
      const txt = $(el).text().trim();
      if (txt) h1Tags.push(txt);
    });

    const h2Tags = [];
    $('h2').each((_, el) => {
      const txt = $(el).text().trim();
      if (txt) h2Tags.push(txt);
    });

    res.json({
      url,
      title,
      description,
      headings: {
        h1: h1Tags.slice(0, 5),
        h2: h2Tags.slice(0, 10)
      },
      status: 'success'
    });
  } catch (error) {
    res.status(500).json({
      error: `Scraping failed: ${error.message}`,
      url: req.body?.url,
      status: 'failed'
    });
  }
});

export default router;
