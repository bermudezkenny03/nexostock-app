import { Body, Controller, Headers, Post } from '@nestjs/common';
import { ApiBearerAuth, ApiTags } from '@nestjs/swagger';
import { CurrentUser, Permission, RequirePermissions, type JwtPayload } from '@nexostock/common';
import { AdvisorService } from '../../application/advisor.service';
import { AdvisorDto } from './advisor.dto';

function bearer(authorization?: string): string {
  return authorization?.startsWith('Bearer ') ? authorization.slice('Bearer '.length) : '';
}

@ApiTags('reports')
@ApiBearerAuth()
@RequirePermissions(Permission.REPORTS_VIEW)
@Controller('reports')
export class AdvisorController {
  constructor(private readonly advisor: AdvisorService) {}

  @Post('advisor')
  asesorar(
    @CurrentUser() actor: JwtPayload,
    @Headers('authorization') authorization: string,
    @Body() dto: AdvisorDto,
  ) {
    return this.advisor.asesorar(
      bearer(authorization),
      actor.businessId,
      dto.pregunta,
      dto.historial,
      actor.permissions,
    );
  }
}
