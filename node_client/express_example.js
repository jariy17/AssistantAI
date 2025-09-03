const express = require('express');
const AssistantAGI = require('./index');

const app = express();
const port = 3000;
const assistant = new AssistantAGI();

app.use(express.json());

// Middleware to handle errors
app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).json({ error: 'Something went wrong!' });
});

// Route to process queries
app.post('/api/process', async (req, res, next) => {
  try {
    const { query } = req.body;
    if (!query) {
      return res.status(400).json({ error: 'Query is required' });
    }
    
    const response = await assistant.process(query);
    res.json({ response });
  } catch (error) {
    next(error);
  }
});

// Route to chat with the agent
app.post('/api/chat', async (req, res, next) => {
  try {
    const { query } = req.body;
    if (!query) {
      return res.status(400).json({ error: 'Query is required' });
    }
    
    const response = await assistant.chat(query);
    res.json({ response });
  } catch (error) {
    next(error);
  }
});

app.listen(port, () => {
  console.log(`Node.js server listening at http://localhost:${port}`);
});
