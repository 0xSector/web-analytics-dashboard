import { useState, useCallback } from 'react';
import PageLayout from '../components/layout/PageLayout';
import BacklinksTable from '../components/tables/BacklinksTable';
import TopReferrers from '../components/charts/TopReferrers';
import { ChartSkeleton, TableSkeleton } from '../components/widgets/LoadingSkeleton';
import { useApi } from '../hooks/useApi';
import { fetchBacklinks, fetchBacklinkStats } from '../api/client';

export default function Backlinks() {
  const [page, setPage] = useState(1);
  const [sortBy, setSortBy] = useState('discovered_at');
  const [sortDir, setSortDir] = useState('desc');

  const { data: backlinksData, loading: blLoading } = useApi(
    () => fetchBacklinks({ page, sort_by: sortBy, sort_dir: sortDir }),
    [page, sortBy, sortDir],
  );
  const { data: stats, loading: statsLoading } = useApi(fetchBacklinkStats);

  const handleSortChange = useCallback((sort: string, dir: string) => {
    setSortBy(sort);
    setSortDir(dir);
    setPage(1);
  }, []);

  return (
    <PageLayout title="Backlinks">
      {/* Chart */}
      <div className="mb-6">
        {statsLoading ? (
          <ChartSkeleton />
        ) : stats ? (
          <TopReferrers data={stats.top_domains} />
        ) : null}
      </div>

      {/* Quality Distribution */}
      {stats && Object.keys(stats.quality_distribution).length > 0 && (
        <div className="grid grid-cols-3 gap-4 mb-6">
          {(['high', 'medium', 'low'] as const).map((tier) => (
            <div key={tier} className={`rounded-xl p-4 text-center border ${
              tier === 'high' ? 'bg-green-50 border-green-200' :
              tier === 'medium' ? 'bg-yellow-50 border-yellow-200' :
              'bg-red-50 border-red-200'
            }`}>
              <p className="text-sm font-medium text-gray-600 capitalize">{tier} Quality</p>
              <p className="text-2xl font-bold mt-1">{stats.quality_distribution[tier] || 0}</p>
            </div>
          ))}
        </div>
      )}

      {/* Table */}
      {blLoading ? (
        <TableSkeleton rows={10} />
      ) : backlinksData ? (
        <BacklinksTable
          data={backlinksData.items}
          total={backlinksData.total}
          page={backlinksData.page}
          pageSize={backlinksData.page_size}
          onPageChange={setPage}
          onSortChange={handleSortChange}
        />
      ) : null}
    </PageLayout>
  );
}
