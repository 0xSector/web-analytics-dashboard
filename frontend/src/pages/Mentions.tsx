import { useState, useCallback } from 'react';
import PageLayout from '../components/layout/PageLayout';
import MentionsTable from '../components/tables/MentionsTable';
import MentionsOverTime from '../components/charts/MentionsOverTime';
import SourceFilter from '../components/filters/SourceFilter';
import DateRangePicker from '../components/filters/DateRangePicker';
import { ChartSkeleton, TableSkeleton } from '../components/widgets/LoadingSkeleton';
import { useApi } from '../hooks/useApi';
import { fetchMentions, fetchMentionStats } from '../api/client';

export default function Mentions() {
  const [source, setSource] = useState('');
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');
  const [page, setPage] = useState(1);
  const [sortBy, setSortBy] = useState('discovered_at');
  const [sortDir, setSortDir] = useState('desc');

  const params: Record<string, string | number> = { page, sort_by: sortBy, sort_dir: sortDir };
  if (source) params.source = source;
  if (dateFrom) params.date_from = dateFrom;
  if (dateTo) params.date_to = dateTo;

  const { data: mentionsData, loading: mentionsLoading } = useApi(
    () => fetchMentions(params),
    [page, source, dateFrom, dateTo, sortBy, sortDir],
  );
  const { data: stats, loading: statsLoading } = useApi(fetchMentionStats);

  const handleSortChange = useCallback((sort: string, dir: string) => {
    setSortBy(sort);
    setSortDir(dir);
    setPage(1);
  }, []);

  return (
    <PageLayout title="Mentions">
      {/* Filters */}
      <div className="flex flex-wrap items-center gap-4 mb-6">
        <SourceFilter value={source} onChange={(v) => { setSource(v); setPage(1); }} />
        <DateRangePicker
          dateFrom={dateFrom}
          dateTo={dateTo}
          onFromChange={(v) => { setDateFrom(v); setPage(1); }}
          onToChange={(v) => { setDateTo(v); setPage(1); }}
        />
      </div>

      {/* Chart */}
      <div className="mb-6">
        {statsLoading ? (
          <ChartSkeleton />
        ) : stats ? (
          <MentionsOverTime data={stats.by_date} />
        ) : null}
      </div>

      {/* Table */}
      {mentionsLoading ? (
        <TableSkeleton rows={10} />
      ) : mentionsData ? (
        <MentionsTable
          data={mentionsData.items}
          total={mentionsData.total}
          page={mentionsData.page}
          pageSize={mentionsData.page_size}
          onPageChange={setPage}
          onSortChange={handleSortChange}
        />
      ) : null}
    </PageLayout>
  );
}
