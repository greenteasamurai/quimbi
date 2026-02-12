# convo-flow

**Progressive conversation state machine for multi-step support flows.**

Build intelligent chatbots that guide users through complex troubleshooting without getting stuck in loops. Perfect for customer support, diagnostics, onboarding, and any multi-step conversation.

## Why?

Traditional chatbots fail when conversations require multiple steps:
- **Repetitive responses** - AI asks the same question twice
- **Lost context** - Forgets what was already discussed
- **No progression** - Can't track diagnostic steps
- **Stuck loops** - Goes in circles instead of moving forward

**convo-flow** solves this with a state machine that tracks conversation progress.

## Features

- **State tracking** - Knows which steps are completed
- **Progressive flows** - Guides users through multi-step processes
- **Anti-repetition** - Never asks the same question twice
- **Dependency management** - Steps can depend on prior steps
- **Priority-based** - Execute high-priority steps first
- **Context-aware** - Access full conversation history
- **TypeScript** - Full type safety
- **Framework-agnostic** - Works with any AI backend

## Installation

```bash
npm install convo-flow
```

## Quick Start

```ts
import { ConversationFlow } from 'convo-flow';

const flow = new ConversationFlow({
  id: 'connection-diagnostics',
  steps: [
    {
      id: 'ask-location',
      condition: ({ allUserText }) => {
        return allUserText.includes('lag') ||
               allUserText.includes('connection');
      },
      response: 'To diagnose this, I need:\n1. Your city\n2. Your ISP\n3. WiFi or wired?'
    },
    {
      id: 'check-outages',
      dependsOn: ['ask-location'],
      condition: ({ currentMessage, completedSteps }) => {
        const providingLocation = currentMessage.split(/\s+/).length >= 2;
        return providingLocation && completedSteps.has('ask-location');
      },
      response: 'Checking for outages in your area... No issues found. Try:\n1. Restart router\n2. Use wired connection\n3. Run traceroute'
    }
  ],
  fallbackResponse: 'I understand. How else can I help?'
});

// Use in your chatbot
const result = await flow.generateResponse({
  message: 'I keep getting lag in matches',
  history: []
});

console.log(result.response);
// "To diagnose this, I need: 1. Your city 2. Your ISP..."
console.log(result.executedStep); // "ask-location"
```

## Core Concepts

### 1. Conversation Steps

Each step has:
- **id** - Unique identifier
- **condition** - When this step should execute
- **response** - What to say when it executes
- **dependsOn** - Required prior steps
- **priority** - Execution order (higher = first)
- **repeatable** - Can execute multiple times

### 2. State Tracking

The flow automatically tracks:
- Which steps have been completed
- What the user has said
- What the agent has said
- Custom context data

### 3. Progressive Execution

Steps execute in order based on:
1. **Priority** (higher first)
2. **Dependencies** (wait for required steps)
3. **Condition** (check if step should run)
4. **Completion** (skip if already done, unless repeatable)

## API Reference

### `ConversationFlow`

Main state machine class.

#### Constructor

```ts
new ConversationFlow({
  id: string,
  description?: string,
  steps: ConversationStep[],
  fallbackResponse?: string | ResponseGenerator,
  context?: any,
  senderIdentifiers?: { agent: string[], user: string[] }
})
```

#### Methods

| Method | Description |
|--------|-------------|
| `generateResponse(options)` | Generate response based on message and history |
| `getCompletedSteps()` | Get array of completed step IDs |
| `isStepCompleted(stepId)` | Check if specific step is done |
| `markStepCompleted(stepId)` | Manually mark step complete |
| `reset()` | Clear all completed steps |
| `exportState()` | Export state for persistence |
| `importState(state)` | Restore state from persistence |

### `ConversationStep`

Step definition.

```ts
interface ConversationStep {
  id: string;
  condition: (context) => boolean;
  response: string | ((context) => string | Promise<string>);
  dependsOn?: string[];
  priority?: number;
  repeatable?: boolean;
  autoComplete?: boolean;
}
```

### Condition Context

Conditions receive:

```ts
{
  currentMessage: string,        // Current user message (lowercase)
  history: Message[],            // Full conversation
  userMessages: Message[],       // User messages only
  agentMessages: Message[],      // Agent messages only
  allUserText: string,           // All user text concatenated
  allAgentText: string,          // All agent text concatenated
  context: any,                  // Custom context
  completedSteps: Set<string>    // Completed step IDs
}
```

### Helper Functions

```ts
import {
  hasKeywords,      // Check if text contains any keyword
  hasAllKeywords,   // Check if text contains all keywords
  stepCompleted,    // Check if step was completed
  dependenciesMet,  // Check if dependencies are met
  allConditions,    // AND multiple conditions
  anyCondition,     // OR multiple conditions
  not               // Negate a condition
} from 'convo-flow';
```

### `StepTracker`

Detect step completion from conversation history.

```ts
import { StepTracker } from 'convo-flow';

const tracker = new StepTracker();

tracker.defineStep('ask-location', {
  keywords: ['city', 'provider', 'isp']
});

const completed = tracker.isStepCompleted('ask-location', history);
```

## Examples

### Connection Diagnostics

```ts
const diagnosticFlow = new ConversationFlow({
  id: 'connection-diagnostics',
  steps: [
    {
      id: 'ask-location',
      priority: 10,
      condition: ({ allUserText }) => {
        return hasKeywords(allUserText, ['lag', 'connection', 'disconnect']);
      },
      response: 'To diagnose this connection issue:\n1. What city?\n2. What ISP?\n3. WiFi or wired?'
    },
    {
      id: 'check-outages',
      dependsOn: ['ask-location'],
      condition: ({ currentMessage }) => {
        // User provided location info (2+ words)
        return currentMessage.split(/\s+/).length >= 2;
      },
      response: async ({ currentMessage, context }) => {
        // Call your outage checking service
        const outages = await checkOutages(currentMessage, context);
        return outages.length > 0
          ? `Found ${outages.length} outages in your area...`
          : 'No outages. Try: 1. Restart router 2. Use wired connection';
      }
    },
    {
      id: 'offer-monitoring',
      dependsOn: ['check-outages'],
      condition: ({ currentMessage }) => {
        return hasKeywords(currentMessage, ['still', 'not working', 'help']);
      },
      response: "I'll flag your account for monitoring. Our network team will investigate routing to your area."
    }
  ],
  fallbackResponse: 'Let me know if you need anything else!'
});
```

### Refund Flow

```ts
const refundFlow = new ConversationFlow({
  id: 'refund-flow',
  steps: [
    {
      id: 'offer-solution',
      condition: ({ allUserText }) => {
        return hasKeywords(allUserText, ['damaged', 'broken', 'defective']);
      },
      response: 'I can offer:\n1. Full refund (24hr processing)\n2. Replacement with expedited shipping\n\nWhich works better?'
    },
    {
      id: 'process-refund',
      dependsOn: ['offer-solution'],
      condition: ({ currentMessage }) => {
        return hasKeywords(currentMessage, ['refund', '1']);
      },
      response: ({ context }) => {
        // Process refund in your system
        return `Refund of $${context.orderAmount} initiated. You'll see it in 2-3 business days.`;
      }
    },
    {
      id: 'ship-replacement',
      dependsOn: ['offer-solution'],
      condition: ({ currentMessage }) => {
        return hasKeywords(currentMessage, ['replacement', '2', 'new one']);
      },
      response: 'Replacement shipping today via FedEx 2-Day. Tracking will be emailed shortly.'
    }
  ]
});
```

### Onboarding Wizard

```ts
const onboardingFlow = new ConversationFlow({
  id: 'onboarding',
  steps: [
    {
      id: 'ask-name',
      condition: ({ completedSteps }) => completedSteps.size === 0,
      response: "Welcome! What's your name?"
    },
    {
      id: 'ask-role',
      dependsOn: ['ask-name'],
      condition: ({ currentMessage }) => currentMessage.length > 0,
      response: 'Nice to meet you! What role are you?\n1. Developer\n2. Designer\n3. Manager'
    },
    {
      id: 'ask-team-size',
      dependsOn: ['ask-role'],
      condition: ({ currentMessage }) => {
        return hasKeywords(currentMessage, ['developer', 'designer', 'manager', '1', '2', '3']);
      },
      response: 'How many people on your team?\n1. Just me\n2. 2-10\n3. 11-50\n4. 50+'
    },
    {
      id: 'complete',
      dependsOn: ['ask-team-size'],
      condition: ({ currentMessage }) => currentMessage.length > 0,
      response: 'Perfect! Your account is all set up. Ready to get started?'
    }
  ]
});
```

### Custom Context

```ts
interface TicketContext {
  ticketId: string;
  customerLTV: number;
  isVIP: boolean;
}

const supportFlow = new ConversationFlow<TicketContext>({
  id: 'vip-support',
  context: {
    ticketId: 'TICKET-123',
    customerLTV: 5000,
    isVIP: true
  },
  steps: [
    {
      id: 'vip-greeting',
      condition: ({ context }) => context.isVIP,
      response: ({ context }) => {
        return `Welcome back! As a valued customer, you're our top priority. How can I help today?`;
      }
    }
  ]
});

// Update context dynamically
supportFlow.updateContext({ customerLTV: 6000 });
```

### State Persistence

```ts
// Save state
const state = flow.exportState();
localStorage.setItem('flow-state', JSON.stringify(state));

// Restore state later
const savedState = JSON.parse(localStorage.getItem('flow-state'));
flow.importState(savedState);
```

### Combining with AI

```ts
import { ConversationFlow } from 'convo-flow';
import { OpenAI } from 'openai';

const openai = new OpenAI();
const flow = new ConversationFlow({ ... });

async function handleMessage(message: string, history: Message[]) {
  // First, check if flow has a scripted response
  const flowResult = await flow.generateResponse({
    message,
    history
  });

  // If flow matched, use its response
  if (!flowResult.usedFallback) {
    return flowResult.response;
  }

  // Otherwise, use AI with flow context
  const completion = await openai.chat.completions.create({
    model: 'gpt-4',
    messages: [
      {
        role: 'system',
        content: `Completed steps: ${flowResult.completedSteps.join(', ')}`
      },
      ...history.map(m => ({
        role: m.sender === 'user' ? 'user' : 'assistant',
        content: m.text
      }))
    ]
  });

  return completion.choices[0].message.content;
}
```

## Advanced Patterns

### Anti-Repetition

```ts
{
  id: 'avoid-repeat',
  condition: ({ allAgentText, currentMessage }) => {
    // Don't ask for location again if we already did
    const alreadyAsked = allAgentText.includes('what city');
    return !alreadyAsked && currentMessage.includes('lag');
  },
  response: 'What city are you in?'
}
```

### Branching Logic

```ts
{
  id: 'handle-yes-or-no',
  dependsOn: ['ask-permission'],
  condition: ({ currentMessage }) => {
    return hasKeywords(currentMessage, ['yes', 'sure', 'okay']);
  },
  response: 'Great! Processing now...'
},
{
  id: 'handle-no',
  dependsOn: ['ask-permission'],
  condition: ({ currentMessage }) => {
    return hasKeywords(currentMessage, ['no', 'cancel', 'nevermind']);
  },
  response: 'No problem! Let me know if you change your mind.'
}
```

### Priority Ordering

```ts
{
  id: 'urgent-issue',
  priority: 100,  // Execute first
  condition: ({ currentMessage }) => currentMessage.includes('urgent'),
  response: 'I see this is urgent. Let me escalate immediately.'
},
{
  id: 'normal-flow',
  priority: 0,  // Execute later
  condition: () => true,
  response: 'How can I help?'
}
```

### Repeatable Steps

```ts
{
  id: 'ask-more-details',
  repeatable: true,  // Can execute multiple times
  condition: ({ currentMessage }) => {
    return hasKeywords(currentMessage, ['tell me more', 'explain']);
  },
  response: 'Sure, what would you like to know more about?'
}
```

## TypeScript

Full TypeScript support:

```ts
import type {
  ConversationStep,
  FlowConfig,
  Message,
  GenerateResponseResult
} from 'convo-flow';

interface MyContext {
  userId: string;
  subscription: 'free' | 'pro';
}

const config: FlowConfig<MyContext> = {
  id: 'my-flow',
  context: { userId: '123', subscription: 'pro' },
  steps: [
    {
      id: 'step-1',
      condition: ({ context }) => context.subscription === 'pro',
      response: 'Welcome, Pro user!'
    }
  ]
};

const flow = new ConversationFlow<MyContext>(config);
```

## Comparison

| Approach | Pros | Cons |
|----------|------|------|
| **Pure AI** | Natural language, flexible | Repetitive, loses track, expensive |
| **Rule-based** | Deterministic, cheap | Brittle, hard to maintain |
| **convo-flow** | Progressive, context-aware, hybrid-ready | Requires upfront flow design |

## Use Cases

- **Customer support diagnostics** - Progressive troubleshooting
- **Refund/return flows** - Multi-step resolution
- **Onboarding wizards** - Step-by-step setup
- **Sales qualification** - Lead scoring conversations
- **Technical support** - Guided problem-solving
- **Account setup** - Progressive profile building

## How It Works

1. **Define steps** - Create flow with conditions and responses
2. **User sends message** - Pass to `generateResponse()`
3. **Find matching step** - Check conditions in priority order
4. **Execute response** - Generate response (string or function)
5. **Track completion** - Mark step as complete
6. **Repeat** - Next message picks up where it left off

## License

MIT

## Contributing

Issues and PRs welcome at https://github.com/yourusername/convo-flow

## Credits

Extracted from [Quimbi](https://github.com/yourusername/quimbi), a customer support intelligence platform.
