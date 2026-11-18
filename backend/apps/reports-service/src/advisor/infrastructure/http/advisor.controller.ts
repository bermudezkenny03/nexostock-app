import { BadRequestException, Body, Controller, ForbiddenException, Headers, Post } from '@nestjs/common';
import { ApiBearerAuth, ApiTags } from '@nestjs/swagger';
import { CurrentUser, Permission, RequirePermissions, type JwtPayload } from '@nexostock/common';
import { AdvisorService } from '../../application/advisor.service';
import { AdvisorDto } from './advisor.dto';

function bearer(authorization?: string): string {
  return authorization?.startsWith('Bearer ') ? authorization.slice('Bearer '.length) : '';
}

function imagenAceptada(valor: string): boolean {
  const tipos = ['data:image/jpeg;base64,', 'data:image/png;base64,', 'data:image/webp;base64,'];
  return tipos.some((tipo) => valor.startsWith(tipo));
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
    if (!actor.roles.includes('OWNER')) {
      throw new ForbiddenException('Nia solo está disponible para el propietario de la tienda');
    }
    if (dto.imagen && !imagenAceptada(dto.imagen)) {
      throw new BadRequestException('La foto tiene que ser JPG, PNG o WebP.');
    }
    if (!dto.pregunta?.trim() && !dto.imagen) {
      throw new BadRequestException('Escribe una pregunta o adjunta una foto.');
    }
    return this.advisor.asesorar(
      bearer(authorization),
      actor.businessId,
      dto.pregunta?.trim() ?? '',
      dto.historial,
      actor.permissions,
      dto.imagen,
    );
  }
}
