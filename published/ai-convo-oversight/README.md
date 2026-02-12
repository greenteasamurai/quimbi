# ai-convo-oversight

**Human-in-the-loop AI conversation oversight for React applications.**

Enable review and editing of AI-generated responses before they're sent to users. Perfect for customer support, compliance-sensitive communications, and any application where AI outputs need human approval.

## Why?

AI is powerful, but not perfect. When AI-generated responses go directly to customers:
- Compliance risks (healthcare, finance, legal)
- Brand reputation damage from inappropriate responses
- Lost nuance in sensitive situations
- Lack of human judgment and empathy

**ai-convo-oversight** puts humans back in control while keeping AI efficiency.

## Features

- **React hook** (`useAiOversight`) for state management
- **Editable draft UI** component with visual highlighting
- **TypeScript** support with full type safety
- **Zero dependencies** (React peer dependency only)
- **Framework-agnostic logic** (easy to port to Vue, Svelte, etc.)
- **Keyboard shortcuts** (Cmd/Ctrl+Enter to send)
- **Accessible** with ARIA labels

## Installation

```bash
npm install ai-convo-oversight
```

## Quick Start

```tsx
import { useAiOversight, AiDraftEditor } from 'ai-convo-oversight';

function CustomerSupport() {
  const {
    draft,
    showEditor,
    isGenerating,
    generateDraft,
    updateDraft,
    sendDraft,
    cancelDraft
  } = useAiOversight({
    generateResponse: async (customerMessage) => {
      const response = await fetch('/api/ai-response', {
        method: 'POST',
        body: JSON.stringify({ message: customerMessage })
      });
      const data = await response.json();
      return data.text;
    },
    onResponseSent: (approvedResponse) => {
      console.log('Human approved:', approvedResponse);
      // Send to customer
    }
  });

  return (
    <div>
      {isGenerating && <p>AI is thinking...</p>}

      {showEditor && (
        <AiDraftEditor
          draft={draft}
          onDraftChange={updateDraft}
          onSend={sendDraft}
          onCancel={cancelDraft}
        />
      )}
    </div>
  );
}
```

## API Reference

### `useAiOversight(options)`

Hook for managing AI response oversight state.

#### Options

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `generateResponse` | `(context: TContext) => string \| Promise<string>` | Yes | Function to generate AI response |
| `onResponseSent` | `(response: string) => void` | No | Callback when response is approved and sent |
| `onDraftCancelled` | `() => void` | No | Callback when draft is cancelled |
| `showDelay` | `number` | No | Delay (ms) before showing editor (default: 0) |

#### Returns

| Property | Type | Description |
|----------|------|-------------|
| `draft` | `string` | Current AI-generated draft text |
| `showEditor` | `boolean` | Whether editor should be shown |
| `isGenerating` | `boolean` | Whether AI is generating response |
| `generateDraft` | `(context: TContext) => Promise<void>` | Trigger AI generation |
| `updateDraft` | `(newDraft: string) => void` | Update draft text |
| `sendDraft` | `() => void` | Send approved draft |
| `cancelDraft` | `() => void` | Cancel and hide editor |
| `reset` | `() => void` | Reset all state |

### `<AiDraftEditor />`

Visual component for editing AI drafts.

#### Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `draft` | `string` | Required | AI draft text |
| `onDraftChange` | `(newDraft: string) => void` | Required | Draft change handler |
| `onSend` | `() => void` | Required | Send handler |
| `onCancel` | `() => void` | Required | Cancel handler |
| `disabled` | `boolean` | `false` | Disable send button |
| `placeholder` | `string` | `"Edit the AI's response..."` | Textarea placeholder |
| `rows` | `number` | `6` | Textarea rows |
| `className` | `string` | `""` | Additional CSS classes |
| `label` | `string` | `"AI DRAFT RESPONSE..."` | Editor label |
| `sendButtonText` | `string` | `"Send AI Response"` | Send button text |
| `cancelButtonText` | `string` | `"Cancel"` | Cancel button text |

## Examples

### Customer Support Chat

```tsx
import { useAiOversight, AiDraftEditor } from 'ai-convo-oversight';

function SupportChat({ ticketId, messages }) {
  const {
    draft,
    showEditor,
    generateDraft,
    updateDraft,
    sendDraft,
    cancelDraft
  } = useAiOversight({
    generateResponse: async ({ messages, ticket }) => {
      // Call your AI service
      return await aiService.generateResponse(messages, ticket);
    },
    onResponseSent: (response) => {
      // Send to customer via your backend
      sendMessageToCustomer(ticketId, response);
    },
    showDelay: 1500 // Show "typing" indicator
  });

  const handleCustomerMessage = async (message) => {
    // Add customer message to UI
    addMessage({ sender: 'customer', text: message });

    // Generate AI draft for agent to review
    await generateDraft({
      messages: [...messages, { sender: 'customer', text: message }],
      ticket: { id: ticketId }
    });
  };

  return (
    <div>
      <MessageList messages={messages} />

      {showEditor && (
        <AiDraftEditor
          draft={draft}
          onDraftChange={updateDraft}
          onSend={sendDraft}
          onCancel={cancelDraft}
        />
      )}

      <input onSend={handleCustomerMessage} />
    </div>
  );
}
```

### With Context-Aware Generation

```tsx
const { generateDraft } = useAiOversight({
  generateResponse: ({ message, history, customerData }) => {
    // Include full conversation context
    const allMessages = history.map(m => m.text).join(' ').toLowerCase();

    // Track what's already been asked
    const askedAboutRefund = allMessages.includes('refund');
    const askedAboutShipping = allMessages.includes('shipping');

    // Generate contextual response
    if (!askedAboutRefund && message.includes('defective')) {
      return "I'm sorry about the defective item. I can process a full refund...";
    }

    // Progressive conversation flow
    if (askedAboutRefund && message.includes('how long')) {
      return "Your refund will be processed within 3-5 business days...";
    }

    return generateFallbackResponse(message, customerData);
  }
});
```

### Custom Styling

```tsx
<AiDraftEditor
  draft={draft}
  onDraftChange={updateDraft}
  onSend={sendDraft}
  onCancel={cancelDraft}
  className="my-custom-class"
  label="Review AI Response"
  sendButtonText="Approve & Send"
  cancelButtonText="Discard"
  rows={8}
/>
```

Then add custom styles:

```css
.my-custom-class {
  background: linear-gradient(to right, #f0f9ff, #e0f2fe);
  border: 2px solid #0ea5e9;
}
```

## Use Cases

### Customer Support
- Review AI responses before sending to customers
- Edit tone, add empathy, fix inaccuracies
- Maintain brand voice consistency

### Healthcare
- Ensure HIPAA compliance in patient communications
- Verify medical accuracy before responding
- Add human judgment to AI suggestions

### Financial Services
- Compliance review for regulatory requirements
- Verify accuracy of financial information
- Human oversight for sensitive transactions

### Legal
- Attorney review of AI-drafted responses
- Ensure privileged information isn't disclosed
- Maintain professional standards

### Education
- Teacher review of AI-generated feedback
- Ensure pedagogically appropriate responses
- Add personalization to student communications

## Styling

The component uses Tailwind CSS classes by default. You have three options:

### 1. Use Tailwind (recommended)
Already using Tailwind? It works out of the box.

### 2. Override with custom classes
```tsx
<AiDraftEditor
  className="custom-editor"
  // Component will apply: "p-4 bg-green-50 ... custom-editor"
/>
```

### 3. Build your own UI
Use just the hook and build custom UI:

```tsx
const { draft, updateDraft, sendDraft } = useAiOversight({...});

return (
  <div className="my-design">
    <textarea value={draft} onChange={e => updateDraft(e.target.value)} />
    <button onClick={sendDraft}>Send</button>
  </div>
);
```

## TypeScript

Full TypeScript support included:

```tsx
import type { UseAiOversightReturn, AiDraftEditorProps } from 'ai-convo-oversight';

interface CustomerMessage {
  id: string;
  text: string;
  sender: 'customer' | 'agent';
}

const oversight: UseAiOversightReturn = useAiOversight<CustomerMessage>({
  generateResponse: (message: CustomerMessage) => {
    return `Response to: ${message.text}`;
  }
});
```

## How It Works

1. **AI generates draft**: Call `generateDraft(context)` with your context
2. **Human reviews**: Draft appears in highlighted editor
3. **Edit as needed**: Human can modify, rewrite, or approve as-is
4. **Send**: Human clicks "Send" to approve and dispatch

The human is always the final decision-maker.

## Comparison to Auto-Send AI

| Aspect | Auto-Send AI | ai-convo-oversight |
|--------|--------------|-------------------|
| **Speed** | Instant | +5-30 seconds human review |
| **Accuracy** | ~85-95% | ~99%+ (human verified) |
| **Compliance** | Risky | Human-approved |
| **Brand Safety** | Moderate risk | High safety |
| **Cost** | Lower | Slightly higher (human time) |
| **Best For** | Low-stakes, high-volume | High-stakes, compliance-critical |

## License

MIT

## Contributing

Issues and PRs welcome at https://github.com/yourusername/ai-convo-oversight

## Credits

Extracted from [Quimbi](https://github.com/yourusername/quimbi), a customer support intelligence platform.
