import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {FilterRetry, filterLength} from './filter';
import {IsolatedSaves, foldersLength} from './folders';

import {FeatureFilm, filmLength} from './film';

function Rehearsals() {
  const format = {width:1280, height:720, fps:30};
  return <>
    <Composition {...format} id="FeatureFilm" component={FeatureFilm} durationInFrames={filmLength}/>
    <Composition {...format} id="FilterRetry" component={FilterRetry} durationInFrames={filterLength}/>
    <Composition {...format} id="IsolatedSaves" component={IsolatedSaves} durationInFrames={foldersLength}/>
  </>;
}
registerRoot(Rehearsals);
