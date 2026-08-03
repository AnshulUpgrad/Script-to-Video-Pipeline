import React from 'react'; import {ApprovedCard} from '../components/ApprovedCard'; import type {SceneProps} from '../types';
export const Scene004: React.FC<SceneProps> = (p) => <ApprovedCard {...p} kicker="SCALE" title="Divide by √d_k" body="The denominator controls the score magnitude before softmax." items={["QKᵀ","÷ √d_k","softmax · V"]} mixed/>; export default Scene004;
