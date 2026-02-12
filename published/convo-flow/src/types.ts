/**
 * Types for conversation flow state machine
 */

/**
 * A single message in the conversation
 */
export interface Message {
  /** Unique message ID */
  id: string;

  /** Who sent the message */
  sender: 'user' | 'agent' | string;

  /** Message content */
  text: string;

  /** Optional timestamp */
  timestamp?: string | Date;

  /** Optional metadata */
  metadata?: Record<string, any>;
}

/**
 * Condition function to check if a step should be executed
 */
export type StepCondition<TContext = any> = (context: {
  /** Current user message */
  currentMessage: string;

  /** All conversation messages */
  history: Message[];

  /** Messages from user only */
  userMessages: Message[];

  /** Messages from agent only */
  agentMessages: Message[];

  /** All user messages concatenated (lowercase) */
  allUserText: string;

  /** All agent messages concatenated (lowercase) */
  allAgentText: string;

  /** Custom context data */
  context: TContext;

  /** Completed step IDs */
  completedSteps: Set<string>;
}) => boolean;

/**
 * Response generator function
 */
export type ResponseGenerator<TContext = any> = (context: {
  /** Current user message */
  currentMessage: string;

  /** All conversation messages */
  history: Message[];

  /** Messages from user only */
  userMessages: Message[];

  /** Messages from agent only */
  agentMessages: Message[];

  /** All user messages concatenated (lowercase) */
  allUserText: string;

  /** All agent messages concatenated (lowercase) */
  allAgentText: string;

  /** Custom context data */
  context: TContext;

  /** Completed step IDs */
  completedSteps: Set<string>;
}) => string | Promise<string>;

/**
 * A single step in the conversation flow
 */
export interface ConversationStep<TContext = any> {
  /** Unique step ID */
  id: string;

  /** Human-readable description */
  description?: string;

  /** Condition to check if this step should execute */
  condition: StepCondition<TContext>;

  /** Response to generate when step executes */
  response: ResponseGenerator<TContext> | string;

  /** Optional priority (higher = executed first, default: 0) */
  priority?: number;

  /** Whether this step can execute multiple times (default: false) */
  repeatable?: boolean;

  /** Step IDs that must complete before this one */
  dependsOn?: string[];

  /** Auto-mark this step as complete after response (default: true) */
  autoComplete?: boolean;
}

/**
 * Configuration for a conversation flow
 */
export interface FlowConfig<TContext = any> {
  /** Unique flow ID */
  id: string;

  /** Flow description */
  description?: string;

  /** Ordered steps in the flow */
  steps: ConversationStep<TContext>[];

  /** Fallback response when no steps match */
  fallbackResponse?: ResponseGenerator<TContext> | string;

  /** Custom context data */
  context?: TContext;

  /** Agent/user sender identifiers (default: 'agent', 'user') */
  senderIdentifiers?: {
    agent: string | string[];
    user: string | string[];
  };
}

/**
 * Options for generating a response
 */
export interface GenerateResponseOptions<TContext = any> {
  /** Current user message */
  message: string;

  /** Conversation history */
  history: Message[];

  /** Custom context */
  context?: TContext;

  /** Manually mark steps as completed */
  markCompleted?: string[];
}

/**
 * Result of generating a response
 */
export interface GenerateResponseResult {
  /** Generated response text */
  response: string;

  /** Step that was executed (if any) */
  executedStep?: string;

  /** All completed step IDs */
  completedSteps: string[];

  /** Whether the fallback was used */
  usedFallback: boolean;
}

/**
 * Options for checking step completion
 */
export interface CheckStepOptions {
  /** Conversation history */
  history: Message[];

  /** Step ID to check */
  stepId: string;

  /** Custom completion detection logic */
  completionDetector?: (agentMessages: string[]) => boolean;
}

/**
 * Built-in helper functions for common conditions
 */
export interface ConditionHelpers {
  /** Check if text contains any of the keywords */
  hasKeywords: (text: string, keywords: string[]) => boolean;

  /** Check if text contains all of the keywords */
  hasAllKeywords: (text: string, keywords: string[]) => boolean;

  /** Check if step was completed */
  stepCompleted: (stepId: string, completedSteps: Set<string>) => boolean;

  /** Check if all dependencies are met */
  dependenciesMet: (dependsOn: string[] | undefined, completedSteps: Set<string>) => boolean;
}
