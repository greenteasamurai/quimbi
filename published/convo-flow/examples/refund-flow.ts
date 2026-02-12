/**
 * Example: E-commerce Refund Flow
 *
 * Multi-step refund/replacement process for damaged orders.
 */

import { ConversationFlow, hasKeywords } from '../src';
import type { Message } from '../src';

interface RefundContext {
  orderId: string;
  orderAmount: number;
  customerName: string;
  customerLTV: number;
}

export const refundFlow = new ConversationFlow<RefundContext>({
  id: 'refund-flow',
  description: 'Handle damaged order refunds and replacements',

  context: {
    orderId: '',
    orderAmount: 0,
    customerName: '',
    customerLTV: 0,
  },

  steps: [
    // Step 1: Offer solution (refund or replacement)
    {
      id: 'offer-solution',
      priority: 10,
      description: 'Present refund or replacement options',

      condition: ({ allUserText }) => {
        return hasKeywords(allUserText, [
          'damaged',
          'broken',
          'defective',
          'wrong item',
          'not working',
        ]);
      },

      response: ({ context }) => {
        return `I'm so sorry to hear your order arrived damaged, ${
          context.customerName || 'there'
        }. That's definitely not the experience we want you to have.\n\nI'd be happy to help resolve this right away. I can offer you either:\n\n1. A full refund (processed within 24 hours)\n2. A replacement shipped with expedited shipping at no charge\n\nCould you also send a quick photo of the damage? This helps our warehouse team prevent similar issues in the future.\n\nWhich option would work best for you?`;
      },
    },

    // Step 2a: Process refund
    {
      id: 'process-refund',
      dependsOn: ['offer-solution'],
      priority: 9,
      description: 'Process full refund',

      condition: ({ currentMessage }) => {
        return hasKeywords(currentMessage, ['refund', '1', 'money back']);
      },

      response: ({ context }) => {
        const amount = context.orderAmount || 87.99;
        const credit = context.customerLTV > 500 ? 20 : 10;

        return `Absolutely, I'll process that refund right now.\n\nI've initiated a full refund of $${amount.toFixed(
          2
        )} to your original payment method. You should see it within 2-3 business days (often sooner).\n\nNo need to return the damaged item - please dispose of it or donate it if possible.\n\nI've also added a $${credit} credit to your account for the inconvenience. Is there anything else I can help with?`;
      },
    },

    // Step 2b: Ship replacement
    {
      id: 'ship-replacement',
      dependsOn: ['offer-solution'],
      priority: 9,
      description: 'Ship replacement with expedited shipping',

      condition: ({ currentMessage }) => {
        return hasKeywords(currentMessage, [
          'replacement',
          '2',
          'new one',
          'send another',
        ]);
      },

      response: ({ context }) => {
        const trackingNumber = `FX${Math.random().toString().slice(2, 14)}`;
        const credit = context.customerLTV > 500 ? 20 : 10;

        return `Perfect! I'm sending out a replacement with expedited shipping right now.\n\nTracking details:\n- Shipping via FedEx 2-Day\n- Expected delivery: Tomorrow by 8pm\n- Tracking #: ${trackingNumber}\n\nYou'll receive an email confirmation shortly. No need to return the damaged item.\n\nI've also added a $${credit} credit to your account as an apology for this hassle. Anything else I can help with today?`;
      },
    },

    // Step 3: Timeline question
    {
      id: 'timeline-question',
      dependsOn: ['process-refund', 'ship-replacement'],
      priority: 7,
      repeatable: true,
      description: 'Answer timeline questions',

      condition: ({ currentMessage, completedSteps }) => {
        const askedTimeline = hasKeywords(currentMessage, [
          'when',
          'how long',
          'timeline',
        ]);
        const hasRefund = completedSteps.has('process-refund');
        const hasReplacement = completedSteps.has('ship-replacement');

        return askedTimeline && (hasRefund || hasReplacement);
      },

      response: ({ completedSteps }) => {
        if (completedSteps.has('process-refund')) {
          return `Your refund should appear in 2-3 business days, though it often shows up sooner. If you don't see it by Friday, please let me know and I'll follow up with our billing team immediately.`;
        }

        return `Your replacement is shipping out today and should arrive tomorrow by 8pm via FedEx 2-Day. You'll get tracking updates via email and text.`;
      },
    },

    // Step 4: Thank you
    {
      id: 'thank-you',
      priority: 5,
      repeatable: true,
      description: 'Handle gratitude',

      condition: ({ currentMessage }) => {
        return hasKeywords(currentMessage, ['thank', 'appreciate', 'thanks']);
      },

      response: ({ context }) => {
        const isVIP = context.customerLTV > 500;

        return isVIP
          ? `You're very welcome, ${
              context.customerName || 'there'
            }! We truly appreciate your business and loyalty. Don't hesitate to reach out if you need anything else!`
          : `You're welcome! Happy to help. Feel free to reach out anytime!`;
      },
    },
  ],

  fallbackResponse: () => {
    return `I want to make sure I'm addressing your concern properly. Could you let me know a bit more about what you're looking for? I'm here to help make this right for you.`;
  },
});

// Example usage
async function runExample() {
  const messages: Message[] = [];

  console.log('=== Refund Flow Example ===\n');

  // Setup context
  refundFlow.updateContext({
    orderId: 'ORD-12345',
    orderAmount: 87.99,
    customerName: 'Jane',
    customerLTV: 650,
  });

  // Simulate conversation
  const userMessages = [
    'My order #12345 arrived damaged',
    "I'd like a refund please",
    'When will I see the refund?',
    'Thanks so much!',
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

    const result = await refundFlow.generateResponse({
      message: userMsg,
      history: messages,
    });

    console.log(`Agent: ${result.response}`);
    console.log(`[Executed: ${result.executedStep || 'fallback'}]`);
    console.log(
      `[Completed steps: ${result.completedSteps.join(', ') || 'none'}]\n`
    );

    const agentMessage: Message = {
      id: (Date.now() + 1).toString(),
      sender: 'agent',
      text: result.response,
      timestamp: new Date().toISOString(),
    };

    messages.push(agentMessage);

    await new Promise(resolve => setTimeout(resolve, 100));
  }

  console.log('=== Flow Complete ===');
  console.log(`Final completed steps: ${refundFlow.getCompletedSteps().join(', ')}`);

  // Show state export/import
  console.log('\n=== State Persistence ===');
  const state = refundFlow.exportState();
  console.log('Exported state:', JSON.stringify(state, null, 2));
}

// Run if executed directly
if (require.main === module) {
  runExample().catch(console.error);
}
