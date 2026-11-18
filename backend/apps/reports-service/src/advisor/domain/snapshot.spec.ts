import { armarSnapshot } from './snapshot';

describe('armarSnapshot', () => {
  const productos = [
    { id: 'a', name: 'Agua', isActive: true, category: { name: 'Bebidas' } },
    { id: 'b', name: 'Arroz', isActive: true, category: { name: 'Abarrotes' } },
  ];

  it('separa lo vendido hoy, ayer, esta semana y en total', () => {
    const snapshot = armarSnapshot(
      productos,
      [],
      [
        { createdAt: '2026-11-18T15:00:00.000Z', lines: [{ productId: 'a', quantity: 2 }] },
        { createdAt: '2026-11-17T15:00:00.000Z', lines: [{ productId: 'b', quantity: 4 }] },
        { createdAt: '2026-11-16T15:00:00.000Z', lines: [{ productId: 'a', quantity: 1 }] },
        { createdAt: '2026-11-15T15:00:00.000Z', lines: [{ productId: 'a', quantity: 9 }] },
      ],
      [],
      new Date('2026-11-18T18:00:00.000Z'),
    );

    const agua = snapshot.productos.find((item) => item.producto_id === 'a');
    const arroz = snapshot.productos.find((item) => item.producto_id === 'b');
    expect(agua).toMatchObject({ unidades_hoy: 2, unidades_ayer: 0, unidades_semana: 3, unidades_vendidas: 12 });
    expect(arroz).toMatchObject({ unidades_hoy: 0, unidades_ayer: 4, unidades_semana: 4, unidades_vendidas: 4 });
  });
});
