import { Card, Statistic } from 'antd';
import type { ReactNode } from 'react';

interface StatsCardProps {
  title: string;
  value: number | string;
  prefix?: ReactNode;
  suffix?: string;
  loading?: boolean;
  valueStyle?: React.CSSProperties;
}

export default function StatsCard({ title, value, prefix, suffix, loading, valueStyle }: StatsCardProps) {
  return (
    <Card hoverable style={{ height: '100%' }}>
      <Statistic
        title={title}
        value={value}
        prefix={prefix}
        suffix={suffix}
        loading={loading}
        valueStyle={valueStyle}
      />
    </Card>
  );
}
