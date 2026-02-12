/**
 * Types for AI Conversation Oversight component
 */

export interface AiDraftEditorProps {
  /** The AI-generated draft response text */
  draft: string;

  /** Callback when the draft is edited */
  onDraftChange: (newDraft: string) => void;

  /** Callback when the user approves and sends the draft */
  onSend: () => void;

  /** Callback when the user cancels the draft */
  onCancel: () => void;

  /** Whether the send button should be disabled */
  disabled?: boolean;

  /** Placeholder text for the textarea */
  placeholder?: string;

  /** Number of rows for the textarea */
  rows?: number;

  /** Custom class names for styling */
  className?: string;

  /** Label text shown above the editor */
  label?: string;

  /** Send button text */
  sendButtonText?: string;

  /** Cancel button text */
  cancelButtonText?: string;
}

export interface UseAiOversightOptions<TContext = any> {
  /** Function to generate AI response based on context */
  generateResponse: (context: TContext) => string | Promise<string>;

  /** Callback when AI response is approved and sent */
  onResponseSent?: (response: string) => void;

  /** Callback when draft is cancelled */
  onDraftCancelled?: () => void;

  /** Optional delay (ms) before showing the editor after generation */
  showDelay?: number;
}

export interface UseAiOversightReturn {
  /** The current AI-generated draft */
  draft: string;

  /** Whether the editor should be shown */
  showEditor: boolean;

  /** Whether AI is currently generating a response */
  isGenerating: boolean;

  /** Trigger AI response generation */
  generateDraft: <TContext>(context: TContext) => Promise<void>;

  /** Update the draft text */
  updateDraft: (newDraft: string) => void;

  /** Send the approved draft */
  sendDraft: () => void;

  /** Cancel and hide the draft editor */
  cancelDraft: () => void;

  /** Reset all state */
  reset: () => void;
}
