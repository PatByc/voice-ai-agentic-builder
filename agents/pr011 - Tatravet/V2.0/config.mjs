import { validateDemoProjectConfig } from '../types.mjs';

// Public client-side link gate, not a credential or authorization secret.
const PUBLIC_LINK_GATE = 'lv7k3';

export default validateDemoProjectConfig({
  id: 'pr011',
  clientName: 'LiniaVet',
  title: 'Tatravet — Klinika Weterynaryjna',
  subtitle: 'Porozmawiaj z asystentem głosowym AI kliniki',
  language: 'pl',
  assistantType: 'vapi-voice',
  providerMode: 'saved-static',
  webRuntimeMode: 'server-transient-until-assistant-id',
  route: '/demo/pr011',
  directLink: `/demo/pr011?key=${PUBLIC_LINK_GATE}`,
  accessKey: PUBLIC_LINK_GATE,
  active: true,
  agent: {
    activeVersion: 'static-v1',
    fallbackVersion: 'v1',
  },
  branding: {
    accentColor: '#b87937',
  },
});
