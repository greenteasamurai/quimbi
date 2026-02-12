/**
 * Example: Customer Support Chat with AI Oversight
 *
 * This example demonstrates how to use ai-convo-oversight in a customer
 * support chat application with context-aware AI response generation.
 */

import React, { useState } from 'react';
import { useAiOversight, AiDraftEditor } from 'ai-convo-oversight';

interface Message {
  id: string;
  sender: 'customer' | 'agent';
  text: string;
  timestamp: string;
}

interface Ticket {
  id: string;
  customerName: string;
  subject: string;
  priority: 'low' | 'normal' | 'high' | 'urgent';
}

export function CustomerSupportChat() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      sender: 'customer',
      text: 'My order #12345 arrived damaged. Can you help?',
      timestamp: '10:30 AM',
    },
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isTyping, setIsTyping] = useState(false);

  const ticket: Ticket = {
    id: 'TICKET-001',
    customerName: 'Jane Smith',
    subject: 'Damaged order',
    priority: 'high',
  };

  // AI Oversight hook
  const {
    draft,
    showEditor,
    isGenerating,
    generateDraft,
    updateDraft,
    sendDraft,
    cancelDraft,
  } = useAiOversight<{ message: string; history: Message[]; ticket: Ticket }>({
    generateResponse: ({ message, history, ticket }) => {
      // Generate context-aware AI response
      return generateContextualResponse(message, history, ticket);
    },
    onResponseSent: (response) => {
      // Add approved AI response to conversation
      const aiMessage: Message = {
        id: Date.now().toString(),
        sender: 'agent',
        text: response,
        timestamp: 'Just now',
      };
      setMessages(prev => [...prev, aiMessage]);
      setIsTyping(false);
    },
    onDraftCancelled: () => {
      setIsTyping(false);
    },
    showDelay: 1500, // Show "AI is typing..." for realism
  });

  // Simulate customer message
  const handleCustomerMessage = async () => {
    if (!inputValue.trim()) return;

    const customerMessage: Message = {
      id: Date.now().toString(),
      sender: 'customer',
      text: inputValue.trim(),
      timestamp: 'Just now',
    };

    setMessages(prev => [...prev, customerMessage]);
    setInputValue('');
    setIsTyping(true);

    // Generate AI draft for agent to review
    await generateDraft({
      message: inputValue.trim(),
      history: [...messages, customerMessage],
      ticket,
    });
  };

  return (
    <div className="max-w-4xl mx-auto p-6">
      <div className="bg-white rounded-lg shadow-lg">
        {/* Header */}
        <div className="border-b p-4">
          <h2 className="text-lg font-semibold">{ticket.subject}</h2>
          <p className="text-sm text-gray-600">
            Customer: {ticket.customerName} | Priority: {ticket.priority.toUpperCase()}
          </p>
        </div>

        {/* Messages */}
        <div className="p-4 h-96 overflow-y-auto space-y-4">
          {messages.map(message => (
            <div
              key={message.id}
              className={`flex ${message.sender === 'customer' ? 'justify-start' : 'justify-end'}`}
            >
              <div
                className={`max-w-xs px-4 py-2 rounded-lg ${
                  message.sender === 'customer'
                    ? 'bg-gray-100 text-gray-900'
                    : 'bg-blue-500 text-white'
                }`}
              >
                <p className="text-sm">{message.text}</p>
                <p className="text-xs mt-1 opacity-70">{message.timestamp}</p>
              </div>
            </div>
          ))}

          {isTyping && !showEditor && (
            <div className="flex justify-end">
              <div className="bg-gray-100 px-4 py-2 rounded-lg">
                <p className="text-sm text-gray-600">AI is generating response...</p>
              </div>
            </div>
          )}
        </div>

        {/* AI Draft Editor */}
        {showEditor && (
          <div className="p-4 border-t">
            <AiDraftEditor
              draft={draft}
              onDraftChange={updateDraft}
              onSend={sendDraft}
              onCancel={cancelDraft}
              label="AI DRAFT - Review and edit before sending to customer"
            />
          </div>
        )}

        {/* Simulate Customer Input */}
        <div className="p-4 border-t">
          <div className="text-xs text-gray-500 mb-2">Simulate customer response:</div>
          <div className="flex gap-2">
            <input
              type="text"
              value={inputValue}
              onChange={e => setInputValue(e.target.value)}
              onKeyPress={e => e.key === 'Enter' && handleCustomerMessage()}
              placeholder="Type as customer..."
              className="flex-1 px-3 py-2 border rounded-lg text-sm"
              disabled={showEditor || isGenerating}
            />
            <button
              onClick={handleCustomerMessage}
              disabled={!inputValue.trim() || showEditor || isGenerating}
              className="px-4 py-2 bg-blue-500 text-white rounded-lg text-sm font-medium hover:bg-blue-600 disabled:bg-gray-300 disabled:cursor-not-allowed"
            >
              Send as Customer
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

/**
 * Generate context-aware AI response
 */
function generateContextualResponse(
  message: string,
  history: Message[],
  ticket: Ticket
): string {
  const lowerMessage = message.toLowerCase();

  // Get conversation context
  const allAgentMessages = history
    .filter(m => m.sender === 'agent')
    .map(m => m.text.toLowerCase())
    .join(' ');

  // Track conversation state
  const offeredRefund = allAgentMessages.includes('refund');
  const offeredReplacement = allAgentMessages.includes('replacement');
  const askedForPhotos = allAgentMessages.includes('photo');

  // Initial response to damaged order
  if (history.length === 1 && !offeredRefund) {
    return `I'm so sorry to hear your order arrived damaged, ${ticket.customerName}. That's definitely not the experience we want you to have.\n\nI'd be happy to help resolve this right away. I can offer you either:\n\n1. A full refund (processed within 24 hours)\n2. A replacement shipped with expedited shipping at no charge\n\nCould you also send a quick photo of the damage? This helps our warehouse team prevent similar issues in the future.\n\nWhich option would work best for you?`;
  }

  // Customer chooses refund
  if (lowerMessage.includes('refund') && !offeredRefund) {
    return `Absolutely, I'll process that refund right now.\n\nI've initiated a full refund of $87.99 to your original payment method. You should see it within 2-3 business days (often sooner).\n\nNo need to return the damaged item - please dispose of it or donate it if possible.\n\nI've also added a $20 credit to your account for the inconvenience. Is there anything else I can help with?`;
  }

  // Customer chooses replacement
  if (
    (lowerMessage.includes('replacement') || lowerMessage.includes('new one')) &&
    !offeredReplacement
  ) {
    return `Perfect! I'm sending out a replacement with expedited shipping right now.\n\nTracking details:\n- Shipping via FedEx 2-Day\n- Expected delivery: Tomorrow by 8pm\n- Tracking #: FX${Math.random().toString().slice(2, 14)}\n\nYou'll receive an email confirmation shortly. No need to return the damaged item.\n\nI've also added a $20 credit to your account as an apology for this hassle. Anything else I can help with today?`;
  }

  // Customer says thank you
  if (lowerMessage.includes('thank') || lowerMessage.includes('appreciate')) {
    return ticket.priority === 'high' || ticket.priority === 'urgent'
      ? `You're very welcome, ${ticket.customerName}! I'm glad we could get this resolved quickly for you. Don't hesitate to reach out if you need anything else. We truly appreciate your business!`
      : `You're welcome! Happy to help. Feel free to reach out anytime!`;
  }

  // Customer asking about timeline
  if (lowerMessage.includes('when') || lowerMessage.includes('how long')) {
    if (offeredRefund) {
      return `Your refund should appear in 2-3 business days, though it often shows up sooner. If you don't see it by Friday, please let me know and I'll follow up with our billing team immediately.`;
    }
    if (offeredReplacement) {
      return `Your replacement is shipping out today and should arrive tomorrow by 8pm via FedEx 2-Day. You'll get tracking updates via email and text.`;
    }
  }

  // Default fallback
  return `I want to make sure I'm addressing your concern properly. Could you let me know a bit more about what you're looking for? I'm here to help make this right for you.`;
}
