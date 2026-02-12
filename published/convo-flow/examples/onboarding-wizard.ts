/**
 * Example: Onboarding Wizard Flow
 *
 * Sequential multi-step user onboarding.
 */

import { ConversationFlow, hasKeywords } from '../src';
import type { Message } from '../src';

interface OnboardingContext {
  userName?: string;
  userRole?: 'developer' | 'designer' | 'manager';
  teamSize?: '1' | '2-10' | '11-50' | '50+';
  primaryUseCase?: string;
}

export const onboardingFlow = new ConversationFlow<OnboardingContext>({
  id: 'onboarding-wizard',
  description: 'Step-by-step user onboarding',

  context: {},

  steps: [
    // Step 1: Welcome and ask name
    {
      id: 'ask-name',
      priority: 10,
      description: 'Welcome user and ask for name',

      condition: ({ completedSteps }) => {
        return completedSteps.size === 0;
      },

      response: () => {
        return `Welcome to our platform! 🎉\n\nI'm here to help you get set up. This will only take a minute.\n\nFirst, what's your name?`;
      },

      autoComplete: false, // Don't auto-complete - we'll do it manually
    },

    // Capture name and ask role
    {
      id: 'ask-role',
      dependsOn: ['ask-name'],
      priority: 9,
      description: 'Capture name and ask for role',

      condition: ({ currentMessage, completedSteps }) => {
        const askedName = completedSteps.has('ask-name');
        const hasResponse = currentMessage.trim().length > 0;

        return askedName && hasResponse;
      },

      response: ({ currentMessage }) => {
        const name = currentMessage
          .split(/\s+/)
          .map(word => word.charAt(0).toUpperCase() + word.slice(1))
          .join(' ');

        // Store name in context (you'd do this via updateContext)
        return `Nice to meet you, ${name}! 👋\n\nWhat best describes your role?\n\n1️⃣ Developer\n2️⃣ Designer\n3️⃣ Product Manager\n4️⃣ Other`;
      },
    },

    // Capture role and ask team size
    {
      id: 'ask-team-size',
      dependsOn: ['ask-role'],
      priority: 8,
      description: 'Capture role and ask team size',

      condition: ({ currentMessage, completedSteps }) => {
        const askedRole = completedSteps.has('ask-role');
        const providedRole = hasKeywords(currentMessage, [
          'developer',
          'designer',
          'manager',
          'product',
          '1',
          '2',
          '3',
          '4',
          'other',
        ]);

        return askedRole && providedRole;
      },

      response: ({ currentMessage }) => {
        let role = 'team member';

        if (hasKeywords(currentMessage, ['developer', '1'])) {
          role = 'Developer';
        } else if (hasKeywords(currentMessage, ['designer', '2'])) {
          role = 'Designer';
        } else if (hasKeywords(currentMessage, ['manager', 'product', '3'])) {
          role = 'Product Manager';
        }

        return `Great! As a ${role}, you'll find lots of tools to help your workflow.\n\nHow many people are on your team?\n\n1️⃣ Just me\n2️⃣ 2-10 people\n3️⃣ 11-50 people\n4️⃣ 50+ people`;
      },
    },

    // Capture team size and ask use case
    {
      id: 'ask-use-case',
      dependsOn: ['ask-team-size'],
      priority: 7,
      description: 'Capture team size and ask primary use case',

      condition: ({ currentMessage, completedSteps }) => {
        const askedTeamSize = completedSteps.has('ask-team-size');
        const providedSize = hasKeywords(currentMessage, [
          'just',
          'me',
          '1',
          '2',
          '3',
          '4',
        ]);

        return askedTeamSize && providedSize;
      },

      response: ({ currentMessage }) => {
        let teamSizeMsg = 'your team';

        if (hasKeywords(currentMessage, ['just', 'me', '1'])) {
          teamSizeMsg = 'solo projects';
        } else if (hasKeywords(currentMessage, ['2'])) {
          teamSizeMsg = 'small teams';
        } else if (hasKeywords(currentMessage, ['3'])) {
          teamSizeMsg = 'growing teams';
        } else if (hasKeywords(currentMessage, ['4'])) {
          teamSizeMsg = 'large organizations';
        }

        return `Perfect! We have great features for ${teamSizeMsg}.\n\nWhat's your primary use case?\n\n1️⃣ Project management\n2️⃣ Team collaboration\n3️⃣ Customer support\n4️⃣ Analytics & reporting\n5️⃣ Just exploring`;
      },
    },

    // Complete onboarding
    {
      id: 'complete-onboarding',
      dependsOn: ['ask-use-case'],
      priority: 6,
      description: 'Finalize onboarding and provide next steps',

      condition: ({ currentMessage, completedSteps }) => {
        const askedUseCase = completedSteps.has('ask-use-case');
        const providedUseCase = currentMessage.trim().length > 0;

        return askedUseCase && providedUseCase;
      },

      response: ({ currentMessage, context }) => {
        let recommendations = '';

        if (hasKeywords(currentMessage, ['project', '1'])) {
          recommendations = `✨ **Recommended for you:**\n- Project templates\n- Task automation\n- Gantt charts`;
        } else if (hasKeywords(currentMessage, ['collaboration', 'team', '2'])) {
          recommendations = `✨ **Recommended for you:**\n- Team workspace\n- Real-time editing\n- @mentions and notifications`;
        } else if (hasKeywords(currentMessage, ['support', 'customer', '3'])) {
          recommendations = `✨ **Recommended for you:**\n- Ticket management\n- Customer inbox\n- Response templates`;
        } else if (hasKeywords(currentMessage, ['analytics', 'reporting', '4'])) {
          recommendations = `✨ **Recommended for you:**\n- Custom dashboards\n- Export reports\n- API integrations`;
        } else {
          recommendations = `✨ **Explore our features:**\n- Interactive tutorial\n- Template gallery\n- Help center`;
        }

        return `Excellent! Your account is all set up! 🎉\n\n${recommendations}\n\n**Next steps:**\n1. Complete the 2-minute interactive tutorial\n2. Invite your team members\n3. Create your first project\n\nReady to dive in?`;
      },
    },

    // Handle "ready to start" confirmation
    {
      id: 'start-tutorial',
      dependsOn: ['complete-onboarding'],
      priority: 5,
      description: 'Launch tutorial',

      condition: ({ currentMessage }) => {
        return hasKeywords(currentMessage, [
          'yes',
          'ready',
          'sure',
          'let\\'s go',
          'start',
        ]);
      },

      response: () => {
        return `🚀 Awesome! Launching your interactive tutorial now...\n\n(In a real app, this would redirect to the tutorial)\n\nIf you need help at any point, just type "help" or click the support button in the bottom right.\n\nHappy building!`;
      },
    },
  ],

  fallbackResponse: ({ completedSteps }) => {
    if (completedSteps.size === 0) {
      return `Welcome! I'm here to help you get started. What's your name?`;
    }

    return `I didn't quite catch that. Could you try again? (Or type "skip" to move to the next step)`;
  },
});

// Example usage
async function runExample() {
  const messages: Message[] = [];

  console.log('=== Onboarding Wizard Example ===\n');

  // Simulate conversation
  const userMessages = [
    'start', // Trigger welcome
    'Sarah Chen',
    'Developer',
    'Just me',
    'Project management',
    'Yes, ready!',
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

    const result = await onboardingFlow.generateResponse({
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

    // Manually complete ask-name step after capturing name
    if (result.executedStep === 'ask-role') {
      onboardingFlow.markStepCompleted('ask-name');
    }

    await new Promise(resolve => setTimeout(resolve, 100));
  }

  console.log('=== Onboarding Complete ===');
  console.log(`Final completed steps: ${onboardingFlow.getCompletedSteps().join(', ')}`);
}

// Run if executed directly
if (require.main === module) {
  runExample().catch(console.error);
}
