import React from 'react'; import {ApprovedCard} from '../components/ApprovedCard'; import type {SceneProps} from '../types';
export const Scene001: React.FC<SceneProps> = (p) => <ApprovedCard {...p} kicker="TECH 501" title="Which tokens matter?" body="Attention connects each token to the context it needs." items={["Token sequence","Context","Importance"]}/>; export default Scene001;
