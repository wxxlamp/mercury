import {fileURLToPath} from 'node:url';
import {GlobalFonts} from '@napi-rs/canvas';

const file=fileURLToPath(new URL('../assets/得意黑/SmileySans-Oblique.ttf',import.meta.url));
const family='Smiley Film';
if(!GlobalFonts.registerFromPath(file,family)) throw new Error('得意黑字体未加载');
export const filmFont=size=>size+'px "'+family+'"';
