// frontend/lib/logging.ts
// Centralized logging utility for frontend

// Define log levels
export enum LogLevel {
  DEBUG = 'DEBUG',
  INFO = 'INFO',
  WARN = 'WARN',
  ERROR = 'ERROR'
}

// Interface for log entries
interface LogEntry {
  timestamp: Date;
  level: LogLevel;
  message: string;
  context?: any;
}

// In-memory log storage for debugging
let logEntries: LogEntry[] = [];

/**
 * Logs a message with the specified level
 * @param level - The severity level of the log
 * @param message - The message to log
 * @param context - Optional context data to include with the log
 */
export const log = (level: LogLevel, message: string, context?: any): void => {
  const logEntry: LogEntry = {
    timestamp: new Date(),
    level,
    message,
    context
  };

  // Store in memory for debugging
  logEntries.push(logEntry);

  // Limit log storage to prevent memory issues
  if (logEntries.length > 1000) {
    logEntries = logEntries.slice(-500); // Keep last 500 entries
  }

  // Output to console based on environment
  if (process.env.NODE_ENV === 'development') {
    const formattedMessage = `[${level}] ${message}`;

    switch (level) {
      case LogLevel.DEBUG:
        console.debug(formattedMessage, context);
        break;
      case LogLevel.INFO:
        console.info(formattedMessage, context);
        break;
      case LogLevel.WARN:
        console.warn(formattedMessage, context);
        break;
      case LogLevel.ERROR:
        console.error(formattedMessage, context);
        break;
      default:
        console.log(formattedMessage, context);
    }
  }

  // In production, you might want to send logs to an external service
  if (process.env.NODE_ENV === 'production') {
    // Example: send to external logging service
    // sendToExternalLogger(logEntry);
  }
};

/**
 * Logs an info message
 * @param message - The message to log
 * @param context - Optional context data
 */
export const info = (message: string, context?: any): void => {
  log(LogLevel.INFO, message, context);
};

/**
 * Logs a warning message
 * @param message - The message to log
 * @param context - Optional context data
 */
export const warn = (message: string, context?: any): void => {
  log(LogLevel.WARN, message, context);
};

/**
 * Logs an error message
 * @param message - The message to log
 * @param context - Optional context data
 */
export const error = (message: string, context?: any): void => {
  log(LogLevel.ERROR, message, context);
};

/**
 * Logs a debug message
 * @param message - The message to log
 * @param context - Optional context data
 */
export const debug = (message: string, context?: any): void => {
  log(LogLevel.DEBUG, message, context);
};

/**
 * Gets recent log entries
 * @returns Array of recent log entries
 */
export const getRecentLogs = (): LogEntry[] => {
  return [...logEntries];
};

/**
 * Clears all stored logs
 */
export const clearLogs = (): void => {
  logEntries = [];
};