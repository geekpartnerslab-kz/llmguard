import { Typography, Tag } from 'antd';
import type { EntityFound } from '../types';

const ENTITY_COLORS: Record<string, string> = {
  PERSON: 'blue',
  PHONE_NUMBER: 'green',
  EMAIL_ADDRESS: 'orange',
  CREDIT_CARD: 'red',
  IBAN_CODE: 'red',
  IP_ADDRESS: 'purple',
  DATE_TIME: 'cyan',
  LOCATION: 'magenta',
  URL: 'geekblue',
  INN: 'volcano',
  PASSPORT_RF: 'gold',
  SNILS: 'lime',
};

function getColor(entityType: string): string {
  return ENTITY_COLORS[entityType] || 'default';
}

interface Props {
  originalText: string;
  anonymizedText: string;
  entities: EntityFound[];
}

export default function AnonymizedTextDiff({ originalText, anonymizedText, entities }: Props) {
  if (!entities || entities.length === 0) {
    return (
      <div style={{ display: 'flex', gap: 24 }}>
        <div style={{ flex: 1 }}>
          <Typography.Text type="secondary">Оригинал:</Typography.Text>
          <Typography.Paragraph style={{ whiteSpace: 'pre-wrap', marginTop: 8, padding: 12, background: '#fafafa', borderRadius: 6 }}>
            {originalText}
          </Typography.Paragraph>
        </div>
        <div style={{ flex: 1 }}>
          <Typography.Text type="secondary">Анонимизировано:</Typography.Text>
          <Typography.Paragraph style={{ whiteSpace: 'pre-wrap', marginTop: 8, padding: 12, background: '#fafafa', borderRadius: 6 }}>
            {anonymizedText}
          </Typography.Paragraph>
        </div>
      </div>
    );
  }

  // Sort entities by start position
  const sorted = [...entities]
    .filter((e) => e.start !== undefined && e.end !== undefined)
    .sort((a, b) => (a.start ?? 0) - (b.start ?? 0));

  // Build highlighted original text
  const segments: React.ReactNode[] = [];
  let lastEnd = 0;

  sorted.forEach((entity, idx) => {
    const start = entity.start ?? 0;
    const end = entity.end ?? 0;
    if (start > lastEnd) {
      segments.push(
        <span key={`text-${idx}`}>{originalText.slice(lastEnd, start)}</span>,
      );
    }
    segments.push(
      <Tag key={`entity-${idx}`} color={getColor(entity.entity_type || '')} style={{ margin: 0 }}>
        {originalText.slice(start, end)}
        <span style={{ fontSize: 10, opacity: 0.7, marginLeft: 4 }}>
          [{entity.entity_type}]
        </span>
      </Tag>,
    );
    lastEnd = end;
  });
  if (lastEnd < originalText.length) {
    segments.push(<span key="tail">{originalText.slice(lastEnd)}</span>);
  }

  return (
    <div style={{ display: 'flex', gap: 24 }}>
      <div style={{ flex: 1 }}>
        <Typography.Text type="secondary">Оригинал (PII выделены):</Typography.Text>
        <div
          style={{
            whiteSpace: 'pre-wrap',
            marginTop: 8,
            padding: 12,
            background: '#fffbe6',
            borderRadius: 6,
            lineHeight: 2,
            border: '1px solid #ffe58f',
          }}
        >
          {segments}
        </div>
      </div>
      <div style={{ flex: 1 }}>
        <Typography.Text type="secondary">Анонимизировано:</Typography.Text>
        <Typography.Paragraph
          style={{
            whiteSpace: 'pre-wrap',
            marginTop: 8,
            padding: 12,
            background: '#f6ffed',
            borderRadius: 6,
            border: '1px solid #b7eb8f',
          }}
        >
          {anonymizedText}
        </Typography.Paragraph>
      </div>
    </div>
  );
}
