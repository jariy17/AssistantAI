const AssistantAGI = require('./index');

// Create an instance of the AssistantAGI client
const assistant = new AssistantAGI();

async function main() {
  try {
    // Example using the process method
    console.log('Processing query...');
    const processResponse = await assistant.process("What's 25 + 17?");
    console.log('Process response:', processResponse);

    // Example using the chat method
    console.log('\nChatting with agent...');
    const chatResponse = await assistant.chat("What's the weather like today?");
    console.log('Chat response:', chatResponse);
  } catch (error) {
    console.error('Error:', error.message);
  }
}

main();
