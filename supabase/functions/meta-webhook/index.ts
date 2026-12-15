// Supabase Edge Function: Meta Instagram & Facebook Webhook (Comment/DM Keyword Auto-Responder)
// Secrets: META_VERIFY_TOKEN, META_APP_SECRET (optional HMAC verify), META_PAGE_ACCESS_TOKEN
// Deploy: supabase functions deploy meta-webhook --no-verify-jwt
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2';

const BASE_URL = Deno.env.get('STORE_BASE_URL') || 'https://theladdustory.in';

const verifySignature = async (req: Request, rawBody: string, appSecret?: string) => {
  if (!appSecret) return true;
  const sig = req.headers.get('x-hub-signature-256') || '';
  if (!sig.startsWith('sha256=')) return false;
  const key = await crypto.subtle.importKey(
    'raw',
    new TextEncoder().encode(appSecret),
    { name: 'HMAC', hash: 'SHA-256' },
    false,
    ['sign']
  );
  const mac = await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(rawBody));
  const hex = Array.from(new Uint8Array(mac)).map((b) => b.toString(16).padStart(2, '0')).join('');
  return `sha256=${hex}` === sig;
};

const matchProductKeyword = (text: string, products: any[]) => {
  const lower = String(text || '').toLowerCase();
  const keywordAliases: Record<string, string[]> = {
    'RAGI-WALNUT': ['ragi', 'walnut', 'finger millet', 'diabetic'],
    'TILL-BLACK-SESAME': ['till', 'til', 'sesame'],
    'SATTU-ALMOND': ['sattu', 'protein', 'almond'],
    'GROUNDNUT': ['groundnut', 'peanut', 'moongfali'],
    'QUINOA-MOONG-DAL': ['quinoa', 'moong'],
    'METHI-FENUGREEK': ['methi', 'fenugreek'],
    'DATES-DRY-FRUITS': ['date', 'dates', 'pops', 'dry fruit', 'sugar free'],
    'POST-DELIVERY-PANJEERI': ['post delivery', 'panjeeri', 'postpartum', 'gond'],
    'JAWAR-PANJEERI': ['jawar', 'jowar', 'sorghum'],
    'SAVORY-MAKHANA': ['makhana', 'foxnut', 'savory'],
    'SAVORY-MURMURA': ['murmura', 'mudi', 'murmure']
  };

  for (const p of products || []) {
    if (p.is_active === false) continue;
    const aliases = keywordAliases[p.sku] || [];
    if (lower.includes(p.sku.toLowerCase()) || lower.includes((p.name || '').toLowerCase()) || aliases.some((a) => lower.includes(a))) {
      return p;
    }
  }
  return null;
};

Deno.serve(async (req) => {
  const url = new URL(req.url);

  if (req.method === 'GET') {
    const mode = url.searchParams.get('hub.mode');
    const token = url.searchParams.get('hub.verify_token');
    const challenge = url.searchParams.get('hub.challenge');
    const verifyToken = Deno.env.get('META_VERIFY_TOKEN') || 'the_laddu_story_meta_verify_2026';
    if (mode === 'subscribe' && token === verifyToken && challenge) {
      return new Response(challenge, { status: 200 });
    }
    return new Response('Verification Token Mismatch', { status: 403 });
  }

  if (req.method !== 'POST') {
    return new Response('Method Not Allowed', { status: 405 });
  }

  const rawBody = await req.text();
  const validSig = await verifySignature(req, rawBody, Deno.env.get('META_APP_SECRET'));
  if (!validSig) {
    return new Response('Invalid Signature', { status: 401 });
  }

  try {
    const payload = JSON.parse(rawBody);
    const supabase = createClient(
      Deno.env.get('SUPABASE_URL')!,
      Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') || Deno.env.get('SUPABASE_ANON_KEY')!
    );
    const { data: products } = await supabase.from('products').select('*');
    const pageToken = Deno.env.get('META_PAGE_ACCESS_TOKEN');

    for (const entry of payload.entry || []) {
      for (const change of entry.changes || []) {
        if (change.field === 'comments' && change.value?.text && change.value?.id) {
          const text = String(change.value.text);
          const matched = matchProductKeyword(text, products || []);
          const wantsOrder = /\b(order|price|link|buy|laddu|pops|menu|cost)\b/i.test(text);

          if ((matched || wantsOrder) && pageToken) {
            const targetLink = matched
              ? `${BASE_URL}/?source=ig_comment&sku=${encodeURIComponent(matched.sku)}&add=1`
              : `${BASE_URL}/?source=ig_comment`;
            const msg = matched
              ? `Namaste! Here is the direct link for ${matched.name} (${matched.w1}: ₹${matched.p500}, ${matched.w2}: ₹${matched.p1k}) crafted with Pure Desi Cow Ghee & Unrefined Jaggery: ${targetLink}`
              : `Namaste! Browse freshly roasted Pure Cow Ghee & Jaggery Laddus and order directly here: ${targetLink}`;

            await fetch(`https://graph.facebook.com/v21.0/${entry.id}/messages?access_token=${encodeURIComponent(pageToken)}`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({
                recipient: { comment_id: change.value.id },
                message: { text: msg }
              })
            }).catch(() => {});
          }
        }
      }
    }

    return new Response(JSON.stringify({ status: 'EVENT_RECEIVED' }), {
      status: 200,
      headers: { 'Content-Type': 'application/json' }
    });
  } catch (err: any) {
    return new Response(JSON.stringify({ error: err?.message || 'Webhook error' }), {
      status: 500,
      headers: { 'Content-Type': 'application/json' }
    });
  }
});
