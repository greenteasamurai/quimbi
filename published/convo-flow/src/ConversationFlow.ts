/**
 * Main conversation flow state machine
 */

import type {
  FlowConfig,
  Message,
  ConversationStep,
  GenerateResponseOptions,
  GenerateResponseResult,
  ResponseGenerator,
} from './types';
import { helpers, dependenciesMet } from './helpers';

/**
 * Conversation flow state machine
 *
 * @example
 * ```ts
 * const flow = new ConversationFlow({
 *   id: 'connection-diagnostics',
 *   steps: [
 *     {
 *       id: 'ask-location',
 *       condition: ({ allUserText }) => allUserText.includes('lag'),
 *       response: 'What city are you playing from?'
 *     }
 *   ]
 * });
 *
 * const result = await flow.generateResponse({
 *   message: 'I keep getting lag',
 *   history: []
 * });
 * ```
 */
export class ConversationFlow<TContext = any> {
  private config: FlowConfig<TContext>;
  private completedSteps: Set<string>;
  private agentIdentifiers: string[];
  private userIdentifiers: string[];

  constructor(config: FlowConfig<TContext>) {
    this.config = config;
    this.completedSteps = new Set();

    // Setup sender identifiers
    const defaultAgent = config.senderIdentifiers?.agent || 'agent';
    const defaultUser = config.senderIdentifiers?.user || 'user';

    this.agentIdentifiers = Array.isArray(defaultAgent) ? defaultAgent : [defaultAgent];
    this.userIdentifiers = Array.isArray(defaultUser) ? defaultUser : [defaultUser];

    // Sort steps by priority (higher first)
    this.config.steps.sort((a, b) => (b.priority || 0) - (a.priority || 0));
  }

  /**
   * Generate response based on current message and history
   */
  async generateResponse(
    options: GenerateResponseOptions<TContext>
  ): Promise<GenerateResponseResult> {
    const { message, history, context, markCompleted } = options;

    // Manually mark steps as completed if specified
    if (markCompleted) {
      markCompleted.forEach(stepId => this.completedSteps.add(stepId));
    }

    // Build context for condition checking
    const ctx = this.buildContext(message, history, context);

    // Find matching step
    const matchingStep = this.findMatchingStep(ctx);

    if (matchingStep) {
      // Generate response from matching step
      const response = await this.executeStep(matchingStep, ctx);

      // Auto-complete step if enabled (default: true)
      if (matchingStep.autoComplete !== false) {
        this.completedSteps.add(matchingStep.id);
      }

      return {
        response,
        executedStep: matchingStep.id,
        completedSteps: Array.from(this.completedSteps),
        usedFallback: false,
      };
    }

    // No matching step - use fallback
    const fallbackResponse = await this.executeFallback(ctx);

    return {
      response: fallbackResponse,
      executedStep: undefined,
      completedSteps: Array.from(this.completedSteps),
      usedFallback: true,
    };
  }

  /**
   * Build context object for condition checking
   */
  private buildContext(
    currentMessage: string,
    history: Message[],
    customContext?: TContext
  ) {
    const userMessages = history.filter(m => this.isUserMessage(m));
    const agentMessages = history.filter(m => this.isAgentMessage(m));

    const allUserText = userMessages.map(m => m.text).join(' ').toLowerCase();
    const allAgentText = agentMessages.map(m => m.text).join(' ').toLowerCase();

    return {
      currentMessage: currentMessage.toLowerCase(),
      history,
      userMessages,
      agentMessages,
      allUserText,
      allAgentText,
      context: customContext || (this.config.context as TContext),
      completedSteps: this.completedSteps,
    };
  }

  /**
   * Find the first matching step based on conditions
   */
  private findMatchingStep(ctx: ReturnType<typeof this.buildContext>): ConversationStep<TContext> | null {
    for (const step of this.config.steps) {
      // Check if step is repeatable or not yet completed
      if (!step.repeatable && this.completedSteps.has(step.id)) {
        continue;
      }

      // Check dependencies
      if (!dependenciesMet(step.dependsOn, this.completedSteps)) {
        continue;
      }

      // Check condition
      try {
        if (step.condition(ctx)) {
          return step;
        }
      } catch (error) {
        console.error(`Error evaluating condition for step ${step.id}:`, error);
      }
    }

    return null;
  }

  /**
   * Execute a step and generate response
   */
  private async executeStep(
    step: ConversationStep<TContext>,
    ctx: ReturnType<typeof this.buildContext>
  ): Promise<string> {
    if (typeof step.response === 'string') {
      return step.response;
    }

    return await Promise.resolve(step.response(ctx));
  }

  /**
   * Execute fallback response
   */
  private async executeFallback(ctx: ReturnType<typeof this.buildContext>): Promise<string> {
    if (!this.config.fallbackResponse) {
      return 'I understand. How can I help you with this?';
    }

    if (typeof this.config.fallbackResponse === 'string') {
      return this.config.fallbackResponse;
    }

    return await Promise.resolve(this.config.fallbackResponse(ctx));
  }

  /**
   * Check if message is from user
   */
  private isUserMessage(message: Message): boolean {
    return this.userIdentifiers.includes(message.sender);
  }

  /**
   * Check if message is from agent
   */
  private isAgentMessage(message: Message): boolean {
    return this.agentIdentifiers.includes(message.sender);
  }

  /**
   * Get all completed step IDs
   */
  getCompletedSteps(): string[] {
    return Array.from(this.completedSteps);
  }

  /**
   * Check if a specific step is completed
   */
  isStepCompleted(stepId: string): boolean {
    return this.completedSteps.has(stepId);
  }

  /**
   * Manually mark a step as completed
   */
  markStepCompleted(stepId: string): void {
    this.completedSteps.add(stepId);
  }

  /**
   * Manually mark a step as incomplete
   */
  markStepIncomplete(stepId: string): void {
    this.completedSteps.delete(stepId);
  }

  /**
   * Reset all completed steps
   */
  reset(): void {
    this.completedSteps.clear();
  }

  /**
   * Get the flow configuration
   */
  getConfig(): FlowConfig<TContext> {
    return this.config;
  }

  /**
   * Update custom context
   */
  updateContext(context: Partial<TContext>): void {
    this.config.context = {
      ...this.config.context,
      ...context,
    } as TContext;
  }

  /**
   * Get current context
   */
  getContext(): TContext | undefined {
    return this.config.context;
  }

  /**
   * Export state for persistence
   */
  exportState(): { completedSteps: string[] } {
    return {
      completedSteps: Array.from(this.completedSteps),
    };
  }

  /**
   * Import state from persistence
   */
  importState(state: { completedSteps: string[] }): void {
    this.completedSteps = new Set(state.completedSteps);
  }
}
