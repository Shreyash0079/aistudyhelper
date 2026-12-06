/**
 * Browser text-to-speech hook.
 * Matches language to a voice; falls back gracefully.
 */
import { useCallback, useRef, useState } from 'react';
import type { Language } from '../types';

const LANG_BCP47: Record<Language, string> = {
  english: 'en',
  marathi: 'mr',
  hindi: 'hi',
};

export interface TTSState {
  speaking: boolean;
  supported: boolean;
  voiceAvailable: boolean;
  error: string | null;
}

export function useTTS(language: Language) {
  const utteranceRef = useRef<SpeechSynthesisUtterance | null>(null);
  const [state, setState] = useState<TTSState>({
    speaking: false,
    supported: typeof window !== 'undefined' && 'speechSynthesis' in window,
    voiceAvailable: false,
    error: null,
  });

  const findVoice = useCallback((): SpeechSynthesisVoice | null => {
    if (!state.supported) return null;
    const voices = window.speechSynthesis.getVoices();
    const lang = LANG_BCP47[language];
    return (
      voices.find((v) => v.lang.startsWith(lang)) ??
      voices.find((v) => v.lang.startsWith('en')) ??
      null
    );
  }, [language, state.supported]);

  const speak = useCallback(
    (text: string) => {
      if (!state.supported) {
        setState((s) => ({ ...s, error: 'Text-to-speech is not supported in this browser.' }));
        return;
      }
      window.speechSynthesis.cancel();
      const voice = findVoice();
      const lang = LANG_BCP47[language];
      const voices = window.speechSynthesis.getVoices();
      const hasMatchingVoice = voices.some((v) => v.lang.startsWith(lang));

      if (!hasMatchingVoice && language !== 'english') {
        setState((s) => ({
          ...s,
          voiceAvailable: false,
          error: `No ${language} voice found on this device. The text is shown above.`,
        }));
      } else {
        setState((s) => ({ ...s, voiceAvailable: true, error: null }));
      }

      const utter = new SpeechSynthesisUtterance(text);
      if (voice) utter.voice = voice;
      utter.lang = lang;
      utter.onstart = () => setState((s) => ({ ...s, speaking: true }));
      utter.onend = () => setState((s) => ({ ...s, speaking: false }));
      utter.onerror = (e) =>
        setState((s) => ({ ...s, speaking: false, error: `TTS error: ${e.error}` }));
      utteranceRef.current = utter;
      window.speechSynthesis.speak(utter);
    },
    [findVoice, language, state.supported],
  );

  const stop = useCallback(() => {
    if (state.supported) window.speechSynthesis.cancel();
    setState((s) => ({ ...s, speaking: false }));
  }, [state.supported]);

  return { speak, stop, ...state };
}
