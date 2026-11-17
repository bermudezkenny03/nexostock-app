import { Module } from '@nestjs/common';
import { AdvisorService } from '../application/advisor.service';
import { INSIGHTS_PORT, STORE_PORT } from '../application/ports';
import { InsightsClient } from './clients/insights.client';
import { StoreReader } from './clients/store.reader';
import { AdvisorController } from './http/advisor.controller';

@Module({
  controllers: [AdvisorController],
  providers: [
    AdvisorService,
    StoreReader,
    InsightsClient,
    { provide: STORE_PORT, useExisting: StoreReader },
    { provide: INSIGHTS_PORT, useExisting: InsightsClient },
  ],
})
export class AdvisorModule {}
