/// <reference types="jest" />
import React from "react";
import { render, fireEvent, waitFor } from '@testing-library/react-native';
import { Text, View, Button } from 'react-native';
import * as Audio from 'expo-av';

import graphMockData from '../__mocks__/graphMockData.json';


jest.mock('expo-av', () => ( {
    Audio: {
        
    }

}));