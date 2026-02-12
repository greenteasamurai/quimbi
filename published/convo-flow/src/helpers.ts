/**
 * Helper utilities for conversation flow conditions
 */

import type { ConditionHelpers } from './types';

/**
 * Check if text contains any of the keywords (case-insensitive)
 */
export function hasKeywords(text: string, keywords: string[]): boolean {
  const lowerText = text.toLowerCase();
  return keywords.some(keyword => lowerText.includes(keyword.toLowerCase()));
}

/**
 * Check if text contains all of the keywords (case-insensitive)
 */
export function hasAllKeywords(text: string, keywords: string[]): boolean {
  const lowerText = text.toLowerCase();
  return keywords.every(keyword => lowerText.includes(keyword.toLowerCase()));
}

/**
 * Check if a step was completed
 */
export function stepCompleted(stepId: string, completedSteps: Set<string>): boolean {
  return completedSteps.has(stepId);
}

/**
 * Check if all dependencies are met
 */
export function dependenciesMet(
  dependsOn: string[] | undefined,
  completedSteps: Set<string>
): boolean {
  if (!dependsOn || dependsOn.length === 0) {
    return true;
  }
  return dependsOn.every(dep => completedSteps.has(dep));
}

/**
 * Helper object with all condition utilities
 */
export const helpers: ConditionHelpers = {
  hasKeywords,
  hasAllKeywords,
  stepCompleted,
  dependenciesMet,
};

/**
 * Create a keyword-based condition checker
 *
 * @example
 * ```ts
 * const isConnectionIssue = keywordCondition(['lag', 'connection', 'disconnect']);
 * ```
 */
export function keywordCondition(
  keywords: string[],
  mode: 'any' | 'all' = 'any'
): (text: string) => boolean {
  return (text: string) => {
    return mode === 'any'
      ? hasKeywords(text, keywords)
      : hasAllKeywords(text, keywords);
  };
}

/**
 * Create a step dependency condition
 *
 * @example
 * ```ts
 * const afterLocationAsked = dependsOnStep('ask-location');
 * ```
 */
export function dependsOnStep(
  ...stepIds: string[]
): (completedSteps: Set<string>) => boolean {
  return (completedSteps: Set<string>) => {
    return dependenciesMet(stepIds, completedSteps);
  };
}

/**
 * Combine multiple conditions with AND logic
 */
export function allConditions<TContext = any>(
  ...conditions: Array<(ctx: any) => boolean>
): (ctx: any) => boolean {
  return (ctx: any) => conditions.every(cond => cond(ctx));
}

/**
 * Combine multiple conditions with OR logic
 */
export function anyCondition<TContext = any>(
  ...conditions: Array<(ctx: any) => boolean>
): (ctx: any) => boolean {
  return (ctx: any) => conditions.some(cond => cond(ctx));
}

/**
 * Negate a condition
 */
export function not<TContext = any>(
  condition: (ctx: any) => boolean
): (ctx: any) => boolean {
  return (ctx: any) => !condition(ctx);
}
