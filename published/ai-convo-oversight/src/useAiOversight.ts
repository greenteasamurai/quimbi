import { useState, useCallback } from 'react';
import type { UseAiOversightOptions, UseAiOversightReturn } from './types';

/**
 * Hook for managing human-in-the-loop AI response oversight.
 *
 * This hook handles the state and logic for generating AI drafts,
 * allowing humans to review/edit them before sending.
 *
 * @example
 * ```tsx
 * const { draft, showEditor, generateDraft, updateDraft, sendDraft, cancelDraft } = useAiOversight({
 *   generateResponse: async (context) => {
 *     const response = await aiService.generate(context);
 *     return response.text;
 *   },
 *   onResponseSent: (response) => {
 *     console.log('Approved response:', response);
 *   }
 * });
 * ```
 */
export function useAiOversight<TContext = any>(
  options: UseAiOversightOptions<TContext>
): UseAiOversightReturn {
  const {
    generateResponse,
    onResponseSent,
    onDraftCancelled,
    showDelay = 0,
  } = options;

  const [draft, setDraft] = useState('');
  const [showEditor, setShowEditor] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);

  const generateDraft = useCallback(
    async (context: TContext) => {
      setIsGenerating(true);

      try {
        const response = await Promise.resolve(generateResponse(context));

        if (showDelay > 0) {
          setTimeout(() => {
            setDraft(response);
            setShowEditor(true);
            setIsGenerating(false);
          }, showDelay);
        } else {
          setDraft(response);
          setShowEditor(true);
          setIsGenerating(false);
        }
      } catch (error) {
        console.error('Error generating AI response:', error);
        setIsGenerating(false);
        throw error;
      }
    },
    [generateResponse, showDelay]
  );

  const updateDraft = useCallback((newDraft: string) => {
    setDraft(newDraft);
  }, []);

  const sendDraft = useCallback(() => {
    if (!draft.trim()) return;

    onResponseSent?.(draft);
    setDraft('');
    setShowEditor(false);
  }, [draft, onResponseSent]);

  const cancelDraft = useCallback(() => {
    setDraft('');
    setShowEditor(false);
    onDraftCancelled?.();
  }, [onDraftCancelled]);

  const reset = useCallback(() => {
    setDraft('');
    setShowEditor(false);
    setIsGenerating(false);
  }, []);

  return {
    draft,
    showEditor,
    isGenerating,
    generateDraft,
    updateDraft,
    sendDraft,
    cancelDraft,
    reset,
  };
}
