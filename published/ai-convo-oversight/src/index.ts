/**
 * ai-convo-oversight
 *
 * Human-in-the-loop AI conversation oversight for React applications.
 *
 * Enables review and editing of AI-generated responses before they're sent,
 * perfect for customer support, compliance-sensitive communications, and
 * any application where AI outputs need human approval.
 */

export { AiDraftEditor } from './AiDraftEditor';
export { useAiOversight } from './useAiOversight';
export type {
  AiDraftEditorProps,
  UseAiOversightOptions,
  UseAiOversightReturn,
} from './types';
