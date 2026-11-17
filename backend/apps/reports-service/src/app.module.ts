import { Module } from '@nestjs/common';
import { APP_GUARD } from '@nestjs/core';
import {
  JwtAuthGuard,
  PermissionsGuard,
  ServiceSecurityModule,
} from '@nexostock/common';
import { AppController } from './app.controller';
import { AppService } from './app.service';
import { AdvisorModule } from './advisor/infrastructure/advisor.module';
import { ReportsModule } from './reports/reports.module';

@Module({
  imports: [ServiceSecurityModule, ReportsModule, AdvisorModule],
  controllers: [AppController],
  providers: [
    AppService,
    { provide: APP_GUARD, useClass: JwtAuthGuard },
    { provide: APP_GUARD, useClass: PermissionsGuard },
  ],
})
export class AppModule {}
