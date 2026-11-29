import { observeHttp, recordHealth, renderMetrics, resetMetrics, routeGroup } from './metrics';

describe('gateway metrics', () => {
  beforeEach(() => {
    resetMetrics();
  });

  it('groups routes without keeping ids', () => {
    expect(routeGroup('/api/health')).toBe('health');
    expect(routeGroup('/api/metrics')).toBe('metrics');
    expect(routeGroup('/api/products/6d9f4c2e-6b1a-4f0e-9c2a-1b7e5d4a3301')).toBe('products');
    expect(routeGroup('/api/sales?page=2')).toBe('sales');
    expect(routeGroup('/api/unknown')).toBe('other');
  });

  it('counts requests and a cumulative latency histogram', () => {
    observeHttp('GET', '/api/products/1', 200, 0.04);
    observeHttp('GET', '/api/products/2', 503, 0.2);
    observeHttp('post', '/api/sales', 201, 0.2);

    const text = renderMetrics();
    expect(text).toContain('nexostock_http_requests_total{method="GET",route="products",status="200"} 1');
    expect(text).toContain('nexostock_http_requests_total{method="GET",route="products",status="503"} 1');
    expect(text).toContain('nexostock_http_requests_total{method="OTHER",route="sales",status="201"} 1');
    expect(text).toContain('nexostock_http_request_duration_seconds_bucket{route="products",le="0.05"} 1');
    expect(text).toContain('nexostock_http_request_duration_seconds_bucket{route="products",le="0.1"} 1');
    expect(text).toContain('nexostock_http_request_duration_seconds_bucket{route="products",le="0.25"} 2');
    expect(text).toContain('nexostock_http_request_duration_seconds_bucket{route="products",le="+Inf"} 2');
    expect(text).toContain('nexostock_http_request_duration_seconds_count{route="products"} 2');
  });

  it('records the health probe used by the availability SLI', () => {
    recordHealth({ auth: 'up', products: 'down', inventory: 'up' });
    recordHealth({ auth: 'up', inventory: 'up', products: 'up' });

    const text = renderMetrics();
    expect(text).toContain('nexostock_health_probe_total{result="degraded"} 1');
    expect(text).toContain('nexostock_health_probe_total{result="ok"} 1');
    expect(text).toContain('nexostock_upstream_up{upstream="auth"} 1');
    expect(text).toContain('nexostock_upstream_up{upstream="products"} 1');
    expect(text).not.toContain('6d9f4c2e');
  });
});
