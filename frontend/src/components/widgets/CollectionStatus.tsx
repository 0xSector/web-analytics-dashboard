import { useState, useEffect } from 'react';
import { fetchCollectionStatus } from '../../api/client';
import type { CollectionRun } from '../../api/types';

interface Props {
  runId: number | null;
  onComplete: () => void;
}

export default function CollectionStatus({ runId, onComplete }: Props) {
  const [run, setRun] = useState<CollectionRun | null>(null);

  useEffect(() => {
    if (!runId) return;
    const interval = setInterval(async () => {
      try {
        const data = await fetchCollectionStatus(runId);
        setRun(data);
        if (data.status === 'completed' || data.status === 'failed') {
          clearInterval(interval);
          onComplete();
        }
      } catch {
        clearInterval(interval);
      }
    }, 2000);
    return () => clearInterval(interval);
  }, [runId, onComplete]);

  if (!runId || !run) return null;

  const phaseLabels: Record<string, string> = {
    collecting: 'Collecting data from sources...',
    saving: 'Saving to database...',
    analyzing: 'Running sentiment & domain analysis...',
    completed: 'Collection complete!',
    failed: 'Collection failed',
    running: 'Starting...',
  };

  const phase = run.phase || run.status;

  return (
    <div className={`rounded-xl border p-4 ${
      run.status === 'completed' ? 'bg-green-50 border-green-200' :
      run.status === 'failed' ? 'bg-red-50 border-red-200' :
      'bg-blue-50 border-blue-200'
    }`}>
      <div className="flex items-center space-x-3">
        {run.status === 'running' && (
          <div className="animate-spin h-5 w-5 border-2 border-visa-blue border-t-transparent rounded-full"></div>
        )}
        <div>
          <p className="font-medium text-sm">
            Run #{run.id} — {phaseLabels[phase] || phase}
          </p>
          {run.status === 'completed' && (
            <p className="text-sm text-green-700">
              Found {run.total_new_items} new items
            </p>
          )}
          {run.status === 'failed' && run.error_message && (
            <p className="text-sm text-red-700">{run.error_message}</p>
          )}
        </div>
      </div>
    </div>
  );
}
