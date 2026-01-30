import { useState } from 'react';
import { triggerCollection } from '../../api/client';

interface Props {
  onStarted: (runId: number) => void;
}

export default function CollectionTrigger({ onStarted }: Props) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleClick = async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await triggerCollection();
      onStarted(result.run_id);
    } catch (e: any) {
      setError(e?.message || 'Failed to start collection');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
      <h3 className="text-lg font-semibold text-visa-navy mb-2">Run Collection</h3>
      <p className="text-sm text-gray-500 mb-4">
        Trigger a new data collection run to find web references to visaonchainanalytics.com
      </p>
      <button
        onClick={handleClick}
        disabled={loading}
        className="px-6 py-2 bg-visa-navy text-white rounded-lg font-medium hover:bg-visa-navy-light disabled:opacity-50 transition-colors"
      >
        {loading ? 'Starting...' : 'Start Collection'}
      </button>
      {error && <p className="text-red-500 text-sm mt-2">{error}</p>}
    </div>
  );
}
