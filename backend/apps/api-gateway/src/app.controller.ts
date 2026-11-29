import { Controller, Get, Header } from '@nestjs/common';
import { recordHealth, renderMetrics } from './metrics';
import { ProxyService } from './proxy.service';

@Controller()
export class AppController {
  constructor(private readonly proxyService: ProxyService) {}

  @Get('health')
  async health() {
    const upstreams = await this.proxyService.upstreamHealth();
    const degraded = Object.values(upstreams).some((status) => status !== 'up');
    recordHealth(upstreams);
    return {
      status: degraded ? 'degraded' : 'ok',
      service: 'api-gateway',
      upstreams,
    };
  }

  @Get('metrics')
  @Header('Content-Type', 'text/plain; version=0.0.4; charset=utf-8')
  metrics(): string {
    return renderMetrics();
  }
}
