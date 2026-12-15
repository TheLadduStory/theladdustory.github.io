// Supabase Edge Function: Meta Conversions API (CAPI) Server-Side Event Relay
// Secrets required in Supabase: META_PIXEL_ID, META_CAPI_ACCESS_TOKEN, optional META_TEST_EVENT_CODE
// Deploy: supabase functions deploy meta-capi --no-verify-jwt

const corsHeaders = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
  'Access-Control-Allow-Methods': 'POST, OPTIONS'
};

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') {
    return new Response('ok', { headers: corsHeaders });
  }
  if (req.method !== 'POST') {
    return new Response(JSON.stringify({ error: 'Method not allowed' }), {
      status: 405,
      headers: { ...corsHeaders, 'Content-Type': 'application/json' }
    });
  }

  try {
    const body = await req.json();
    const pixelId = Deno.env.get('META_PIXEL_ID') || body.pixel_id;
    const accessToken = Deno.env.get('META_CAPI_ACCESS_TOKEN');

    if (!pixelId || !accessToken) {
      return new Response(
        JSON.stringify({ skipped: true, reason: 'META_PIXEL_ID or META_CAPI_ACCESS_TOKEN secret not configured' }),
        { status: 200, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
      );
    }

    const clientIp =
      req.headers.get('x-forwarded-for')?.split(',')[0]?.trim() ||
      req.headers.get('cf-connecting-ip') ||
      undefined;
    const userAgent = req.headers.get('user-agent') || undefined;

    const eventPayload: any = {
      event_name: body.event_name,
      event_time: body.event_time || Math.floor(Date.now() / 1000),
      event_id: body.event_id,
      action_source: body.action_source || 'website',
      event_source_url: body.event_source_url || 'https://theladdustory.in/',
      user_data: {
        ...(body.user_data || {}),
        ...(clientIp ? { client_ip_address: clientIp } : {}),
        ...(userAgent ? { client_user_agent: userAgent } : {})
      },
      custom_data: body.custom_data || {}
    };

    const metaBody: any = { data: [eventPayload] };
    const testCode = Deno.env.get('META_TEST_EVENT_CODE') || body.test_event_code;
    if (testCode) metaBody.test_event_code = testCode;

    const graphRes = await fetch(
      `https://graph.facebook.com/v21.0/${encodeURIComponent(pixelId)}/events?access_token=${encodeURIComponent(accessToken)}`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(metaBody)
      }
    );

    const graphData = await graphRes.json();
    return new Response(JSON.stringify({ ok: graphRes.ok, meta: graphData }), {
      status: graphRes.ok ? 200 : 502,
      headers: { ...corsHeaders, 'Content-Type': 'application/json' }
    });
  } catch (err: any) {
    return new Response(JSON.stringify({ error: err?.message || 'CAPI error' }), {
      status: 500,
      headers: { ...corsHeaders, 'Content-Type': 'application/json' }
    });
  }
});
