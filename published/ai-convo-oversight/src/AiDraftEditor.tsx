import React from 'react';
import type { AiDraftEditorProps } from './types';

/**
 * Visual component for editing AI-generated draft responses.
 *
 * Displays a highlighted textarea with the AI draft, allowing human
 * review and editing before approval.
 *
 * @example
 * ```tsx
 * <AiDraftEditor
 *   draft={aiDraft}
 *   onDraftChange={setAiDraft}
 *   onSend={handleSend}
 *   onCancel={handleCancel}
 * />
 * ```
 */
export function AiDraftEditor({
  draft,
  onDraftChange,
  onSend,
  onCancel,
  disabled = false,
  placeholder = 'Edit the AI\'s response...',
  rows = 6,
  className = '',
  label = 'AI DRAFT RESPONSE (EDIT BEFORE SENDING)',
  sendButtonText = 'Send AI Response',
  cancelButtonText = 'Cancel',
}: AiDraftEditorProps) {
  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    // Allow Cmd/Ctrl+Enter to send
    if ((e.metaKey || e.ctrlKey) && e.key === 'Enter' && !disabled && draft.trim()) {
      e.preventDefault();
      onSend();
    }
  };

  return (
    <div
      className={`p-4 bg-green-50 border-2 border-green-300 rounded-lg ${className}`}
      role="region"
      aria-label="AI draft response editor"
    >
      <div className="text-xs font-medium text-green-700 mb-2">
        {label}
      </div>

      <textarea
        value={draft}
        onChange={(e) => onDraftChange(e.target.value)}
        onKeyDown={handleKeyDown}
        className="w-full px-3 py-2 border border-green-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500 text-sm resize-none"
        rows={rows}
        placeholder={placeholder}
        aria-label="Edit AI response draft"
      />

      <div className="mt-2 flex gap-2 justify-end">
        <button
          onClick={onCancel}
          className="px-4 py-2 bg-gray-400 text-white rounded-lg text-sm font-medium hover:bg-gray-500 transition-colors"
          aria-label="Cancel draft"
        >
          {cancelButtonText}
        </button>

        <button
          onClick={onSend}
          disabled={disabled || !draft.trim()}
          className="px-4 py-2 bg-green-600 text-white rounded-lg text-sm font-medium hover:bg-green-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
          aria-label="Send approved response"
        >
          {sendButtonText}
        </button>
      </div>

      <div className="mt-2 text-xs text-gray-500">
        Tip: Press Cmd/Ctrl+Enter to send
      </div>
    </div>
  );
}
