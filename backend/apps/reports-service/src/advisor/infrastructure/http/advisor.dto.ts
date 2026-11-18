import { IsArray, IsOptional, IsString, MaxLength } from 'class-validator';

export class AdvisorDto {
  @IsOptional()
  @IsString()
  @MaxLength(500)
  pregunta?: string;

  @IsOptional()
  @IsString()
  @MaxLength(1_900_000)
  imagen?: string;

  @IsOptional()
  @IsArray()
  historial?: unknown[];
}
