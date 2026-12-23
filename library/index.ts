/**
 * Biblioteca de piezas. Para añadir una pieza: crear el constructor en
 * parts/<familia>.ts y añadir el array aquí. El id es lo que usan los productos
 * en "use" ("gen:cylinder", "lib:washer"…).
 */
import { generators } from './generators';
import { hardware } from './parts/hardware';
import { electrical } from './parts/electrical';
import { ikeaHardware } from './parts/ikea-hardware';
import { pax } from './parts/ikea-pax';
import { kallax } from './parts/ikea-kallax';
import { kallaxFrame } from './parts/ikea-kallax-frame';
import { billy } from './parts/ikea-billy'
import { bollpojke } from './parts/ikea-bollpojke';
import { altillo } from './parts/ikea-altillo';
import { billyMesa } from './parts/ikea-billy-mesa';
import { knarrevik } from './parts/ikea-knarrevik';
import { lack } from './parts/ikea-lack';
import { clips } from './parts/ikea-clips';
import { sonhult } from './parts/ikea-sonhult';
import { gladom } from './parts/ikea-gladom';
import { kronoren } from './parts/ikea-kronoren';
import { raggbergShelf } from './parts/ikea-raggberg-shelf';
import { neiden } from './parts/ikea-neiden';
import { nammaro } from './parts/ikea-nammaro';
import { nammaroTable } from './parts/ikea-nammaro-table';
import { nammaroDining } from './parts/ikea-nammaro-dining';
import { nammaroScreen } from './parts/ikea-nammaro-screen';
import { nammaroBack } from './parts/ikea-nammaro-back';
import { nammaroBench } from './parts/ikea-nammaro-bench';
import { people } from './parts/people';
import type { LibEntry } from './types';

export type { LibEntry, BuildCtx } from './types';

const all: LibEntry[] = [...generators, ...hardware, ...electrical, ...ikeaHardware, ...pax, ...kallax, ...kallaxFrame, ...billy, ...bollpojke, ...altillo, ...billyMesa, ...knarrevik, ...lack, ...clips, ...sonhult, ...gladom, ...kronoren, ...raggbergShelf, ...neiden, ...nammaro, ...nammaroBench, ...nammaroBack, ...nammaroTable, ...nammaroDining, ...nammaroScreen, ...people];

export const LIBRARY = new Map<string, LibEntry>();
for (const e of all) {
  if (LIBRARY.has(e.id)) throw new Error(`Pieza duplicada en la biblioteca: ${e.id}`);
  LIBRARY.set(e.id, e);
}
