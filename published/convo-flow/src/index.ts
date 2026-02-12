/**
 * convo-flow
 *
 * Progressive conversation state machine for multi-step support flows.
 *
 * Build intelligent chatbots that track diagnostic progress, prevent
 * repetitive responses, and guide users through complex troubleshooting
 * without getting stuck in loops.
 */

export { ConversationFlow } from './ConversationFlow';
export { StepTracker, createStepTracker } from './StepTracker';
export * from './helpers';
export type {
  Message,
  ConversationStep,
  FlowConfig,
  StepCondition,
  ResponseGenerator,
  GenerateResponseOptions,
  GenerateResponseResult,
  CheckStepOptions,
  ConditionHelpers,
} from './types';
