import { useState, useCallback } from 'react';
import PageLayout from '../components/layout/PageLayout';
import CollectionTrigger from '../components/widgets/CollectionTrigger';
import CollectionStatus from '../components/widgets/CollectionStatus';
import { useApi } from '../hooks/useApi';
import { fetchCollectionHistory } from '../api/client';
import { formatDate } from '../utils/formatters';
import type { CollectionRun } from '../api/types';

export default function Collection() {
  const [activeRunId, setActiveRunId] = useState<number | null>(null);
  const { data: history, loading, refetch } = useApi(fetchCollectionHistory);

  const handleStarted = useCallback((runId: number) => {
    setActiveRunId(runId);
  }, []);

  const handleComplete = useCallback(() => {
    setActiveRunId(null);
    refetch();
  }, [refetch]);

  const statusBadge = (run: CollectionRun) => {
    const colors: Record<string, string> = {
      completed: 'bg-green-100 text-green-700',
      running: 'bg-blue-100 text-blue-700',
      failed: 'bg-red-100 text-red-700',
    };
    return (
      <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${colors[run.status] || 'bg-gray-100 text-gray-700'}`}>
        {run.status}
      </span>
    );
  };

  return (
    <PageLayout title="Data Collection">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <CollectionTrigger onStarted={handleStarted} />
        {activeRunId && (
          <CollectionStatus runId={activeRunId} onComplete={handleComplete} />
        )}
      </div>

      {/* Run History */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-visa-navy">Collection History</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Run ID</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Started</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Finished</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">New Items</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Error</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {loading ? (
                <tr>
                  <td colSpan={6} className="px-4 py-8 text-center text-gray-400">Loading...</td>
                </tr>
              ) : !history || history.length === 0 ? (
                <tr>
                  <td colSpan={6} className="px-4 py-8 text-center text-gray-400">
                    No collection runs yet. Click "Start Collection" to begin.
                  </td>
                </tr>
              ) : (
                history.map((run) => (
                  <tr key={run.id} className="hover:bg-gray-50">
                    <td className="px-4 py-3 text-sm font-medium">#{run.id}</td>
                    <td className="px-4 py-3">{statusBadge(run)}</td>
                    <td className="px-4 py-3 text-sm text-gray-500">{formatDate(run.started_at)}</td>
                    <td className="px-4 py-3 text-sm text-gray-500">{formatDate(run.finished_at)}</td>
                    <td className="px-4 py-3 text-sm font-medium">{run.total_new_items}</td>
                    <td className="px-4 py-3 text-sm text-red-500">{run.error_message || '—'}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </PageLayout>
  );
}
