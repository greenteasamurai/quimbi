/**
 * Example: Connection Diagnostics Flow
 *
 * Progressive troubleshooting for connection/lag issues.
 * Based on the Quimbi gaming support flow.
 */

import { ConversationFlow, hasKeywords } from '../src';
import type { Message } from '../src';

interface DiagnosticsContext {
  playerName: string;
  gameRegion: string;
  restoredRating: boolean;
}

export const connectionDiagnosticsFlow = new ConversationFlow<DiagnosticsContext>({
  id: 'connection-diagnostics',
  description: 'Multi-step connection issue diagnostics',

  context: {
    playerName: '',
    gameRegion: 'US-EAST',
    restoredRating: false,
  },

  steps: [
    // Step 1: Ask for location info
    {
      id: 'ask-location',
      priority: 10,
      description: 'Request user location and ISP details',

      condition: ({ allUserText, completedSteps }) => {
        const isConnectionIssue = hasKeywords(allUserText, [
          'lag',
          'connection',
          'disconnect',
          'unstable',
          'latency',
        ]);
        const notAskedYet = !completedSteps.has('ask-location');

        return isConnectionIssue && notAskedYet;
      },

      response: ({ allUserText }) => {
        const mentionedEndOfMatch =
          allUserText.includes('end') && allUserText.includes('match');

        return `Thanks for reporting this${
          mentionedEndOfMatch
            ? ' - the fact that it happens at the end of matches is really helpful'
            : ''
        }. To help diagnose this connection issue, I need a bit more info:\n\n1. What city are you playing from?\n2. Who's your internet service provider (ISP)?\n3. Are you on WiFi or wired connection?\n\nThis will help me check if there are any known issues with routing to our servers from your area.`;
      },
    },

    // Step 2: User provided location - simulate outage check
    {
      id: 'check-outages',
      dependsOn: ['ask-location'],
      priority: 9,
      description: 'Check for outages in user area',

      condition: ({ currentMessage, completedSteps }) => {
        const askedForLocation = completedSteps.has('ask-location');
        const checkedOutages = completedSteps.has('check-outages');

        // Detect if user is providing location (2+ words, not expressing desire)
        const providingLocationInfo =
          askedForLocation &&
          !checkedOutages &&
          currentMessage.split(/[\s,]+/).length >= 2 &&
          !hasKeywords(currentMessage, ['want', 'need', 'just', 'play']);

        return providingLocationInfo;
      },

      response: ({ context }) => {
        return `Thanks for that info! Let me check our server routing for your area...\n\nI'm checking for any reported outages or routing issues affecting your ISP in that region... I'm not seeing any widespread outages right now, but there could be localized routing inefficiencies.\n\nHere's what I recommend to diagnose further:\n\n1. Run a traceroute to our game servers (this shows where packets are being delayed)\n2. Try using a wired connection if you're on WiFi - this often reduces packet loss significantly\n3. Restart your router/modem to clear any cached routing\n\n${
          !context.restoredRating
            ? "I'm also restoring your 50 rating points right now and adding 100,000 VC as compensation for the frustration. You should see both within the next hour."
            : ''
        }\n\nCan you try these steps and let me know if the lag improves?`;
      },
    },

    // Step 3: User wants to play / expressed frustration
    {
      id: 'offer-monitoring',
      dependsOn: ['check-outages'],
      priority: 8,
      description: 'Offer account monitoring as final step',

      condition: ({ currentMessage, completedSteps }) => {
        const checkedOutages = completedSteps.has('check-outages');
        const notOfferedMonitoring = !completedSteps.has('offer-monitoring');
        const expressingFrustration = hasKeywords(currentMessage, [
          'want',
          'play',
          'just',
          'need',
          'frustrated',
        ]);

        return checkedOutages && notOfferedMonitoring && expressingFrustration;
      },

      response: ({ context }) => {
        return `I completely understand - you just want to get back to playing without issues. Here's what I'm going to do:\n\n1. I'm flagging your account to monitor for any odd latency activity over the next 7 days\n2. If we detect any patterns, our network team will investigate the routing to your area specifically\n3. ${
          !context.restoredRating
            ? 'Your rating points and VC compensation are being applied right now'
            : 'You should already have your rating points and VC compensation'
        }\n\nIn the meantime, try the wired connection if you haven't already - that often makes a big difference. Is there anything else I can help you with today?`;
      },
    },

    // Step 4: Thank you response
    {
      id: 'thank-you',
      dependsOn: ['offer-monitoring'],
      priority: 7,
      repeatable: true,
      description: 'Handle thank you message',

      condition: ({ currentMessage }) => {
        return hasKeywords(currentMessage, ['thank', 'appreciate', 'thanks']);
      },

      response: ({ context }) => {
        const isVIP = context.playerName.length > 0; // Example VIP detection

        return isVIP
          ? `You're very welcome, ${context.playerName}! As one of our top players, your satisfaction is our priority. I've got your account flagged for monitoring, so we'll be keeping an eye on this. Feel free to reach out anytime if you need further assistance. Happy gaming!`
          : `You're welcome! I'm glad I could help. Don't hesitate to reach out if the issue persists. Happy gaming!`;
      },
    },

    // Step 5: Final closure
    {
      id: 'final-closure',
      dependsOn: ['offer-monitoring'],
      priority: 5,
      description: 'Default closure after monitoring offered',

      condition: ({ completedSteps }) => {
        return completedSteps.has('offer-monitoring');
      },

      response: () => {
        return `I've documented everything we've discussed and escalated the issue to our network team. Your account is flagged for monitoring, so if we detect any patterns we'll reach out proactively. Is there anything else I can assist you with?`;
      },
    },
  ],

  fallbackResponse: ({ completedSteps }) => {
    // Avoid generic repetitive responses
    if (completedSteps.size > 0) {
      return `Let me make sure I understand correctly - you're experiencing lag/connection issues and want them resolved so you can play competitively? What would be the most helpful outcome for you right now?`;
    }

    return `Thanks for the additional information. I'm reviewing your account details and will make sure this gets the attention it deserves. What would be the most helpful next step for you?`;
  },
});

// Example usage
async function runExample() {
  const messages: Message[] = [];

  console.log('=== Connection Diagnostics Flow Example ===\n');

  // Simulate conversation
  const userMessages = [
    "I keep getting lag spikes at the end of every match and lost 50 rating because of it",
    "Denver, Colorado. Comcast. WiFi",
    "I just want to play without this happening",
    "Thanks for the help"
  ];

  for (const userMsg of userMessages) {
    console.log(`User: ${userMsg}`);

    const userMessage: Message = {
      id: Date.now().toString(),
      sender: 'user',
      text: userMsg,
      timestamp: new Date().toISOString(),
    };

    messages.push(userMessage);

    const result = await connectionDiagnosticsFlow.generateResponse({
      message: userMsg,
      history: messages,
    });

    console.log(`Agent: ${result.response}`);
    console.log(`[Executed: ${result.executedStep || 'fallback'}]`);
    console.log(`[Completed steps: ${result.completedSteps.join(', ') || 'none'}]\n`);

    const agentMessage: Message = {
      id: (Date.now() + 1).toString(),
      sender: 'agent',
      text: result.response,
      timestamp: new Date().toISOString(),
    };

    messages.push(agentMessage);

    // Small delay for readability
    await new Promise(resolve => setTimeout(resolve, 100));
  }

  console.log('=== Flow Complete ===');
  console.log(`Final completed steps: ${connectionDiagnosticsFlow.getCompletedSteps().join(', ')}`);
}

// Run if executed directly
if (require.main === module) {
  runExample().catch(console.error);
}
