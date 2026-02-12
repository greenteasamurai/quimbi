/**
 * Utility for tracking step completion based on conversation history
 */

import type { Message, CheckStepOptions } from './types';
import { hasKeywords } from './helpers';

/**
 * Step tracker for detecting completion from conversation history
 *
 * Useful when you want to detect if a step was completed by analyzing
 * the conversation rather than tracking state explicitly.
 *
 * @example
 * ```ts
 * const tracker = new StepTracker();
 *
 * // Define how to detect step completion
 * tracker.defineStep('ask-location', {
 *   keywords: ['city', 'provider', 'isp']
 * });
 *
 * // Check if step was completed in conversation
 * const wasAsked = tracker.isStepCompleted('ask-location', history);
 * ```
 */
export class StepTracker {
  private stepDetectors: Map<
    string,
    {
      keywords?: string[];
      allKeywords?: boolean;
      custom?: (agentMessages: string[]) => boolean;
    }
  >;

  constructor() {
    this.stepDetectors = new Map();
  }

  /**
   * Define how to detect step completion from conversation
   */
  defineStep(
    stepId: string,
    detector: {
      /** Keywords to search for in agent messages */
      keywords?: string[];

      /** Require all keywords (default: false = any keyword) */
      allKeywords?: boolean;

      /** Custom detection logic */
      custom?: (agentMessages: string[]) => boolean;
    }
  ): void {
    this.stepDetectors.set(stepId, detector);
  }

  /**
   * Check if a step was completed based on conversation history
   */
  isStepCompleted(
    stepId: string,
    history: Message[],
    agentIdentifier: string | string[] = 'agent'
  ): boolean {
    const detector = this.stepDetectors.get(stepId);
    if (!detector) {
      throw new Error(`Step "${stepId}" not defined in tracker`);
    }

    // Get agent messages
    const identifiers = Array.isArray(agentIdentifier)
      ? agentIdentifier
      : [agentIdentifier];
    const agentMessages = history
      .filter(m => identifiers.includes(m.sender))
      .map(m => m.text.toLowerCase());

    // Custom detector takes precedence
    if (detector.custom) {
      return detector.custom(agentMessages);
    }

    // Keyword-based detection
    if (detector.keywords) {
      const allAgentText = agentMessages.join(' ');

      if (detector.allKeywords) {
        return detector.keywords.every(keyword =>
          allAgentText.includes(keyword.toLowerCase())
        );
      }

      return hasKeywords(allAgentText, detector.keywords);
    }

    return false;
  }

  /**
   * Get all completed steps from conversation history
   */
  getCompletedSteps(
    history: Message[],
    agentIdentifier: string | string[] = 'agent'
  ): string[] {
    const completed: string[] = [];

    for (const [stepId] of this.stepDetectors) {
      if (this.isStepCompleted(stepId, history, agentIdentifier)) {
        completed.push(stepId);
      }
    }

    return completed;
  }

  /**
   * Get completion status for all defined steps
   */
  getStepStatus(
    history: Message[],
    agentIdentifier: string | string[] = 'agent'
  ): Record<string, boolean> {
    const status: Record<string, boolean> = {};

    for (const [stepId] of this.stepDetectors) {
      status[stepId] = this.isStepCompleted(stepId, history, agentIdentifier);
    }

    return status;
  }

  /**
   * Clear all step definitions
   */
  clear(): void {
    this.stepDetectors.clear();
  }

  /**
   * Remove a specific step definition
   */
  removeStep(stepId: string): void {
    this.stepDetectors.delete(stepId);
  }

  /**
   * Check if a step is defined
   */
  hasStep(stepId: string): boolean {
    return this.stepDetectors.has(stepId);
  }

  /**
   * Get all defined step IDs
   */
  getDefinedSteps(): string[] {
    return Array.from(this.stepDetectors.keys());
  }
}

/**
 * Create a step tracker with predefined steps
 *
 * @example
 * ```ts
 * const tracker = createStepTracker({
 *   'ask-location': { keywords: ['city', 'provider'] },
 *   'check-outages': { keywords: ['outage', 'routing'] }
 * });
 * ```
 */
export function createStepTracker(
  steps: Record<
    string,
    {
      keywords?: string[];
      allKeywords?: boolean;
      custom?: (agentMessages: string[]) => boolean;
    }
  >
): StepTracker {
  const tracker = new StepTracker();

  for (const [stepId, detector] of Object.entries(steps)) {
    tracker.defineStep(stepId, detector);
  }

  return tracker;
}
