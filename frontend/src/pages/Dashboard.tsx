import PageLayout from '../components/layout/PageLayout';
import StatCard from '../components/widgets/StatCard';
import MentionsOverTime from '../components/charts/MentionsOverTime';
import TopReferrers from '../components/charts/TopReferrers';
import SourceBreakdown from '../components/charts/SourceBreakdown';
import SentimentGauge from '../components/charts/SentimentGauge';
import { CardSkeleton, ChartSkeleton } from '../components/widgets/LoadingSkeleton';
import { useApi } from '../hooks/useApi';
import { fetchDashboardSummary, fetchSentiment } from '../api/client';
import { formatNumber } from '../utils/formatters';

export default function Dashboard() {
  const { data: summary, loading } = useApi(fetchDashboardSummary);
  const { data: sentiment } = useApi(fetchSentiment);

  return (
    <PageLayout title="Dashboard">
      {/* Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {loading ? (
          <>
            <CardSkeleton />
            <CardSkeleton />
            <CardSkeleton />
            <CardSkeleton />
          </>
        ) : summary ? (
          <>
            <StatCard label="Total Mentions" value={formatNumber(summary.total_mentions)} />
            <StatCard label="New This Week" value={formatNumber(summary.new_this_week)} color="text-green-600" />
            <StatCard label="Unique Referrers" value={formatNumber(summary.unique_referrers)} color="text-visa-blue" />
            <StatCard
              label="Avg Sentiment"
              value={summary.avg_sentiment.toFixed(2)}
              color={summary.avg_sentiment > 0.05 ? 'text-green-600' : summary.avg_sentiment < -0.05 ? 'text-red-600' : 'text-gray-600'}
            />
          </>
        ) : null}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {loading ? (
          <>
            <ChartSkeleton />
            <ChartSkeleton />
          </>
        ) : summary ? (
          <>
            <MentionsOverTime data={summary.mentions_over_time} />
            <TopReferrers data={summary.top_referrers} />
          </>
        ) : null}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {loading ? (
          <>
            <ChartSkeleton />
            <ChartSkeleton />
          </>
        ) : (
          <>
            {summary && <SourceBreakdown data={summary.source_breakdown} />}
            {sentiment && (
              <SentimentGauge
                positive={sentiment.positive}
                neutral={sentiment.neutral}
                negative={sentiment.negative}
                averageScore={sentiment.average_score}
              />
            )}
          </>
        )}
      </div>
    </PageLayout>
  );
}
