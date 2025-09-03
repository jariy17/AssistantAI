const axios = require('axios');

class AssistantAGI {
  constructor(baseUrl = 'http://localhost:5000') {
    this.baseUrl = baseUrl;
  }

  /**
   * Process a query using the AssistantAGI process function
   * @param {string} query - The query to process
   * @returns {Promise<string>} - The response from the assistant
   */
  async process(query) {
    try {
      const response = await axios.post(`${this.baseUrl}/process`, { query });
      return response.data.response;
    } catch (error) {
      if (error.response) {
        throw new Error(`API Error: ${error.response.data.error}`);
      } else {
        throw new Error(`Network Error: ${error.message}`);
      }
    }
  }

  /**
   * Chat with the AssistantAGI agent
   * @param {string} query - The chat message
   * @returns {Promise<string>} - The response from the assistant
   */
  async chat(query) {
    try {
      const response = await axios.post(`${this.baseUrl}/chat`, { query });
      return response.data.response;
    } catch (error) {
      if (error.response) {
        throw new Error(`API Error: ${error.response.data.error}`);
      } else {
        throw new Error(`Network Error: ${error.message}`);
      }
    }
  }
}

module.exports = AssistantAGI;
