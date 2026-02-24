import type { TranscriptData } from './types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export class APIError extends Error {
  constructor(
    message: string,
    public status?: number,
    public data?: unknown
  ) {
    super(message);
    this.name = 'APIError';
  }
}

async function handleErrorResponse(response: Response, fallback: string) {
  const errorData = await response.json().catch(() => ({}));
  throw new APIError(
    (errorData as Record<string, string>).detail || fallback,
    response.status,
    errorData
  );
}

/**
 * Extract transcript data as JSON.
 */
export async function extractTranscript(file: File): Promise<TranscriptData> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE_URL}/extract`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) await handleErrorResponse(response, 'Failed to extract transcript data');
  return response.json();
}

/**
 * Generate and download a PDF report (free preview — no payment).
 */
export async function generateReport(file: File): Promise<Blob> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE_URL}/generate-report`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) await handleErrorResponse(response, 'Failed to generate report');
  return response.blob();
}

/**
 * Health check.
 */
export async function checkHealth(): Promise<{ status: string }> {
  const response = await fetch(`${API_BASE_URL}/health`);
  if (!response.ok) throw new APIError('Backend is not responding', response.status);
  return response.json();
}
