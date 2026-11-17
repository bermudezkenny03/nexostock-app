import { IsArray, IsOptional, IsString, MaxLength, MinLength } from 'class-validator';

export class AdvisorDto {
  @IsString()
  @MinLength(1)
  @MaxLength(500)
  pregunta!: string;

  @IsOptional()
  @IsArray()
  historial?: unknown[];
}
