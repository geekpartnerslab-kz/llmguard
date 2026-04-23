import { useEffect, useState } from 'react';
import {
  Card, Input, Button, Select, Space, Row, Col, Typography, Spin, Divider, message, Tag,
} from 'antd';
import { SendOutlined, SafetyOutlined, ThunderboltOutlined } from '@ant-design/icons';
import AnonymizedTextDiff from '../components/AnonymizedTextDiff';
import { useConfigStore } from '../store/useConfigStore';
import { playgroundAnonymize, playgroundChat } from '../api/client';
import type { AnonymizeResponse, PlaygroundChatResponse, EntityFound } from '../types';

const LANGUAGE_OPTIONS = [
  { value: 'ru', label: 'Русский' },
  { value: 'en', label: 'English' },
  { value: 'de', label: 'Deutsch' },
  { value: 'es', label: 'Espanol' },
  { value: 'fr', label: 'Francais' },
];

export default function Playground() {
  const { endpoints, loadEndpoints } = useConfigStore();
  const [inputText, setInputText] = useState('');
  const [language, setLanguage] = useState('ru');
  const [selectedEndpoint, setSelectedEndpoint] = useState<string | undefined>(undefined);
  const [model, setModel] = useState('');

  // Results
  const [anonymizeResult, setAnonymizeResult] = useState<AnonymizeResponse | null>(null);
  const [chatResult, setChatResult] = useState<PlaygroundChatResponse | null>(null);
  const [anonymizing, setAnonymizing] = useState(false);
  const [chatting, setChatting] = useState(false);

  useEffect(() => {
    loadEndpoints();
  }, [loadEndpoints]);

  const handleAnonymize = async () => {
    if (!inputText.trim()) {
      message.warning('Введите текст');
      return;
    }
    setAnonymizing(true);
    setChatResult(null);
    try {
      const res = await playgroundAnonymize(inputText, language);
      setAnonymizeResult(res);
    } catch {
      message.error('Ошибка анонимизации');
    } finally {
      setAnonymizing(false);
    }
  };

  const handleChat = async () => {
    if (!inputText.trim()) {
      message.warning('Введите текст');
      return;
    }
    setChatting(true);
    try {
      const res = await playgroundChat(inputText, language, selectedEndpoint, model || undefined);
      setChatResult(res);
      setAnonymizeResult({
        anonymized_text: res.anonymized_text,
        session_id: res.session_id,
        entities_found: res.entities_found,
      });
    } catch {
      message.error('Ошибка при отправке в LLM');
    } finally {
      setChatting(false);
    }
  };

  const endpointOptions = endpoints.map((ep) => ({
    value: ep.id || '',
    label: `${ep.name}${ep.is_active ? ' (активный)' : ''}`,
  }));

  return (
    <Spin spinning={anonymizing || chatting}>
      <Card title="Текст для обработки">
        <Input.TextArea
          rows={6}
          placeholder="Введите текст с персональными данными для анонимизации...&#10;&#10;Например: Иванов Иван Иванович, телефон +7 (999) 123-45-67, email ivan@example.com, ИНН 1234567890"
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          style={{ marginBottom: 16 }}
        />

        <Row gutter={16} align="middle">
          <Col>
            <Space>
              <Typography.Text>Язык:</Typography.Text>
              <Select
                value={language}
                onChange={setLanguage}
                options={LANGUAGE_OPTIONS}
                style={{ width: 140 }}
              />
            </Space>
          </Col>
          <Col>
            <Space>
              <Typography.Text>Эндпоинт:</Typography.Text>
              <Select
                value={selectedEndpoint}
                onChange={setSelectedEndpoint}
                options={endpointOptions}
                placeholder="Автовыбор (активный)"
                allowClear
                style={{ width: 240 }}
              />
            </Space>
          </Col>
          <Col>
            <Space>
              <Typography.Text>Модель:</Typography.Text>
              <Input
                value={model}
                onChange={(e) => setModel(e.target.value)}
                placeholder="По умолчанию"
                style={{ width: 160 }}
              />
            </Space>
          </Col>
          <Col flex="auto" style={{ textAlign: 'right' }}>
            <Space>
              <Button
                type="primary"
                icon={<SafetyOutlined />}
                onClick={handleAnonymize}
                loading={anonymizing}
              >
                Анонимизировать
              </Button>
              <Button
                type="primary"
                icon={<SendOutlined />}
                onClick={handleChat}
                loading={chatting}
                style={{ background: '#52c41a', borderColor: '#52c41a' }}
              >
                Отправить в LLM
              </Button>
            </Space>
          </Col>
        </Row>
      </Card>

      {anonymizeResult && (
        <Card title="Результат анонимизации" style={{ marginTop: 16 }}>
          <AnonymizedTextDiff
            originalText={inputText}
            anonymizedText={anonymizeResult.anonymized_text}
            entities={anonymizeResult.entities_found}
          />

          {anonymizeResult.entities_found.length > 0 && (
            <>
              <Divider />
              <Typography.Text strong>Найденные сущности:</Typography.Text>
              <div style={{ marginTop: 8 }}>
                {anonymizeResult.entities_found.map((e: EntityFound, i: number) => (
                  <Tag key={i} color="blue" style={{ marginBottom: 4 }}>
                    {e.entity_type}
                    {e.score ? ` (${(e.score * 100).toFixed(0)}%)` : ''}
                    {e.original_value ? `: ${e.original_value}` : ''}
                  </Tag>
                ))}
              </div>
            </>
          )}
        </Card>
      )}

      {chatResult && (
        <Card
          title={
            <Space>
              <ThunderboltOutlined />
              Ответ LLM (полный цикл)
            </Space>
          }
          style={{ marginTop: 16 }}
        >
          <Row gutter={24}>
            <Col span={12}>
              <Typography.Text strong>Ответ LLM (анонимизированный):</Typography.Text>
              <Typography.Paragraph
                style={{
                  whiteSpace: 'pre-wrap',
                  marginTop: 8,
                  padding: 12,
                  background: '#f0f5ff',
                  borderRadius: 6,
                  border: '1px solid #adc6ff',
                  minHeight: 100,
                }}
                copyable
              >
                {chatResult.llm_response}
              </Typography.Paragraph>
            </Col>
            <Col span={12}>
              <Typography.Text strong>Деанонимизированный ответ:</Typography.Text>
              <Typography.Paragraph
                style={{
                  whiteSpace: 'pre-wrap',
                  marginTop: 8,
                  padding: 12,
                  background: '#f6ffed',
                  borderRadius: 6,
                  border: '1px solid #b7eb8f',
                  minHeight: 100,
                }}
                copyable
              >
                {chatResult.deanonymized_response}
              </Typography.Paragraph>
            </Col>
          </Row>
        </Card>
      )}
    </Spin>
  );
}
