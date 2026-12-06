import { useEffect, useRef, useCallback } from 'react';
import { getJobStatus } from '../api/client';
import type { JobResponse, JobStatus } from '../types';

const TERMINAL_STATUSES: JobStatus[] = ['ready', 'failed'];

export function useJobPoller(
  jobId: string | null,
  onUpdate: (job: JobResponse) => void,
  intervalMs = 2000,
) {
  const timer = useRef<ReturnType<typeof setInterval> | null>(null);

  const stop = useCallback(() => {
    if (timer.current) {
      clearInterval(timer.current);
      timer.current = null;
    }
  }, []);

  useEffect(() => {
    if (!jobId) return;

    const poll = async () => {
      try {
        const job = await getJobStatus(jobId);
        onUpdate(job);
        if (TERMINAL_STATUSES.includes(job.status)) {
          stop();
        }
      } catch {
        // Keep polling on transient errors
      }
    };

    poll(); // immediate first check
    timer.current = setInterval(poll, intervalMs);
    return stop;
  }, [jobId, onUpdate, intervalMs, stop]);
}
