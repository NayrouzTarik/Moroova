"use client";

import { ChangeEvent, FormEvent, Suspense, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useAuth } from "@/components/AuthProvider";
import { apiClient, ApiError, ChatMessageItem, ConversationItem, TripRecord } from "@/lib/api";
import styles from "./concierge.module.css";

interface CuratedOption {
  id: string;
  day: number;
  time: string;
  title: string;
  subtitle: string;
  price: number;
  unitLabel: string;
  totalMultiplier: number;
  summaryLabel: string;
  image: string;
  kind: "transfer" | "stay" | "experience";
}

function PaperclipIcon() {
  return (
    <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48" />
    </svg>
  );
}

function MicIcon() {
  return (
    <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round">
      <rect x="9" y="2" width="6" height="12" rx="3" />
      <path d="M5 10a7 7 0 0 0 14 0" />
      <line x1="12" y1="17" x2="12" y2="22" />
    </svg>
  );
}

function SendIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
      <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z" />
    </svg>
  );
}

function BrandStar() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
      <circle cx="12" cy="12" r="3" />
      <path d="M12 2v4M12 18v4M2 12h4M18 12h4M4.9 4.9l2.8 2.8M16.3 16.3l2.8 2.8M19.1 4.9l-2.8 2.8M7.7 16.3l-2.8 2.8" />
    </svg>
  );
}

function ConciergeWorkspaceInner() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const initialQuery = searchParams.get("q") ?? "";
  const { user, accessToken, isReady } = useAuth();

  const [conversations, setConversations] = useState<ConversationItem[]>([]);
  const [trips, setTrips] = useState<TripRecord[]>([]);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessageItem[]>([]);
  const [draft, setDraft] = useState(initialQuery);
  const [language, setLanguage] = useState("en");
  const [sending, setSending] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [returnedOptions, setReturnedOptions] = useState<CuratedOption[]>([]);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [pendingFiles, setPendingFiles] = useState<string[]>([]);
  const [voiceNoteUrl, setVoiceNoteUrl] = useState<string | null>(null);
  const [recording, setRecording] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);

  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);

  useEffect(() => {
    if (!accessToken) return;
    Promise.all([apiClient.listConversations(accessToken), apiClient.listTrips(accessToken)])
      .then(([convos, myTrips]) => {
        setConversations(convos);
        setTrips(myTrips);
        if (convos.length > 0 && !activeId) setActiveId(convos[0].id);
      })
      .catch(() => {
        // Non-blocking
      });
  }, [accessToken, activeId]);

  useEffect(() => {
    if (!accessToken || !activeId) return;
    apiClient
      .listMessages(accessToken, activeId)
      .then(setMessages)
      .catch((err) => setError(err instanceof ApiError ? err.message : "Failed to load messages."));
  }, [accessToken, activeId]);

  function toggleOption(id: string) {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id],
    );
  }

  async function handleNewConversation() {
    if (!accessToken) return;
    setError(null);
    setReturnedOptions([]);
    setSelectedIds([]);
    try {
      const created = await apiClient.createConversation(accessToken, language);
      setConversations((prev) => [created, ...prev]);
      setActiveId(created.id);
      setMessages([]);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unable to start conversation.");
    }
  }

  async function handleDeleteConversation(id: string) {
    if (!accessToken) return;
    if (!window.confirm("Delete this conversation from your history?")) return;
    try {
      await apiClient.deleteConversation(accessToken, id);
      setConversations((prev) => prev.filter((c) => c.id !== id));
      if (activeId === id) {
        setActiveId(null);
        setMessages([]);
        setReturnedOptions([]);
        setSelectedIds([]);
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not delete conversation.");
    }
  }

  async function handleSend(e: FormEvent) {
    e.preventDefault();
    if (!accessToken || (!draft.trim() && pendingFiles.length === 0 && !voiceNoteUrl)) return;
    setError(null);
    setSending(true);
    try {
      let targetId = activeId;
      if (!targetId) {
        const created = await apiClient.createConversation(accessToken, language);
        setConversations((prev) => [created, ...prev]);
        setActiveId(created.id);
        targetId = created.id;
      }
      const extra = pendingFiles.length > 0 ? `\n[Attached: ${pendingFiles.join(", ")}]` : "";
      const voice = voiceNoteUrl ? "\n[Voice note attached]" : "";
      const res = await apiClient.sendMessage(
        accessToken,
        targetId,
        `${draft.trim() || "Shared attachment"}${extra}${voice}`,
        language,
      );
      setMessages((prev) => [...prev, res.customer_message, res.assistant_message]);
      setDraft("");
      setPendingFiles([]);
      setVoiceNoteUrl(null);

      // Extract real structured options only when returned by LLM tool actions
      const discovered: CuratedOption[] = [];
      for (const action of res.tool_actions) {
        const list = (action.data?.destinations as Array<Record<string, unknown>> | undefined) ?? [];
        list.forEach((d, idx) => {
          const name = String(d.name ?? "Morocco stop");
          discovered.push({
            id: `${name.toLowerCase()}-${idx}`,
            day: idx + 1,
            time: "Flexible",
            title: name,
            subtitle: Array.isArray(d.highlights) ? d.highlights.slice(0, 3).join(" · ") : String(d.region ?? ""),
            price: 0,
            unitLabel: "",
            totalMultiplier: 1,
            summaryLabel: name,
            image: name.toLowerCase().includes("fes")
              ? "/images/fes.jpg"
              : name.toLowerCase().includes("chef")
                ? "/images/chefchaouen.jpg"
                : name.toLowerCase().includes("essaouira")
                  ? "/images/essaouira.jpg"
                  : name.toLowerCase().includes("merzouga") || name.toLowerCase().includes("sahara")
                    ? "/images/sahara-merzouga.jpg"
                    : "/images/marrakech.jpg",
            kind: "experience",
          });
        });
      }
      if (discovered.length > 0) setReturnedOptions(discovered);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Message could not be sent.");
    } finally {
      setSending(false);
    }
  }

  async function handleToggleVoice() {
    if (recording) {
      recorderRef.current?.stop();
      setRecording(false);
      return;
    }
    setNotice(null);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const rec = new MediaRecorder(stream);
      chunksRef.current = [];
      rec.ondataavailable = (evt) => {
        if (evt.data.size > 0) chunksRef.current.push(evt.data);
      };
      rec.onstop = () => {
        setVoiceNoteUrl(URL.createObjectURL(new Blob(chunksRef.current, { type: "audio/webm" })));
        stream.getTracks().forEach((t) => t.stop());
        setNotice("Voice note ready. Automated AI voice replies activate in Phase 5.");
      };
      recorderRef.current = rec;
      rec.start();
      setRecording(true);
    } catch {
      setNotice("Microphone permission denied or unavailable.");
    }
  }

  function handleFilePick(e: ChangeEvent<HTMLInputElement>) {
    const names = Array.from(e.target.files ?? []).map((f) => f.name);
    if (names.length > 0) setPendingFiles((prev) => [...prev, ...names]);
    e.target.value = "";
  }

  async function handleReviewBooking() {
    if (!accessToken || selectedOptions.length === 0) return;
    setSaving(true);
    setError(null);
    try {
      const created = await apiClient.createTrip(accessToken, {
        title: `${selectedOptions[0].title} Trip`,
        destination_city: selectedOptions.map((o) => o.title).join(", "),
        party_size: 2,
        currency: "EUR",
      });
      router.push(`/my-trips/${created.id}`);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not save trip.");
    } finally {
      setSaving(false);
    }
  }

  if (!isReady) return <div className={styles.authPane}>Loading concierge...</div>;

  if (!user || !accessToken) {
    return (
      <div className={styles.authSplit}>
        <section className={styles.authVisual}>
          <img src="/images/sahara-merzouga.jpg" alt="Sahara dunes at sunset" className={styles.authVisualImg} />
          <div className={styles.authVisualScrim} aria-hidden="true" />
          <div className={styles.authVisualContent}>
            <span className={styles.authVisualTag}>MOROOVA Concierge</span>
            <h2 className={styles.authVisualTitle}>Curated Morocco journeys with live trip briefs.</h2>
          </div>
        </section>
        <section className={styles.authPane}>
          <div className={styles.authGate}>
            <div className={styles.gateLogo}>
              <img src="/brand/moroova-logo.png" alt="MOROOVA" />
              <span style={{ fontFamily: "var(--font-display)", fontWeight: 700, letterSpacing: "0.14em" }}>
                MOROOVA
              </span>
            </div>
            <h1 style={{ fontFamily: "var(--font-display)", fontSize: "1.8rem", fontWeight: 500 }}>
              Sign in to plan your trip
            </h1>
            <div className={styles.gateActions}>
              <Link href="/login" className={styles.gateSecondary}>Sign in</Link>
              <Link href="/register" className={styles.gatePrimary}>Create account</Link>
            </div>
          </div>
        </section>
      </div>
    );
  }

  const userInitial = (user.full_name || user.email || "M").slice(0, 1).toUpperCase();
  const selectedOptions = returnedOptions.filter((o) => selectedIds.includes(o.id));
  const estimatedTotal = selectedOptions.reduce((sum, o) => sum + o.price * o.totalMultiplier, 0);

  return (
    <div className={styles.shell}>
      {/* Left Sidebar: New chat, Language, History */}
      <aside className={styles.sidebar} aria-label="Conversations and language">
        <button type="button" className={styles.sideNewBtn} onClick={() => void handleNewConversation()}>
          + New conversation
        </button>

        <div>
          <div className={styles.sideHeading}>Language</div>
          <div className={styles.langGroup} style={{ width: "100%", display: "grid", gridTemplateColumns: "repeat(4, 1fr)" }}>
            {(["en", "fr", "ar", "ary"] as const).map((code) => (
              <button
                key={code}
                type="button"
                className={`${styles.langBtn} ${language === code ? styles.langBtnActive : ""}`}
                onClick={() => setLanguage(code)}
              >
                {code.toUpperCase()}
              </button>
            ))}
          </div>
        </div>

        <div>
          <div className={styles.sideHeading}>History</div>
          <div className={styles.historyList}>
            {conversations.length === 0 ? (
              <span className={styles.briefSub}>No past conversations.</span>
            ) : (
              conversations.map((c) => (
                <div
                  key={c.id}
                  className={`${styles.historyRow} ${activeId === c.id ? styles.historyRowActive : ""}`}
                >
                  <button
                    type="button"
                    className={styles.historyItem}
                    onClick={() => {
                      setActiveId(c.id);
                      setReturnedOptions([]);
                      setSelectedIds([]);
                    }}
                  >
                    {c.language.toUpperCase()} · {new Date(c.created_at).toLocaleDateString()}
                  </button>
                  <button
                    type="button"
                    className={styles.historyDelete}
                    aria-label="Delete conversation"
                    title="Delete conversation"
                    onClick={() => void handleDeleteConversation(c.id)}
                  >
                    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
                      <polyline points="3 6 5 6 21 6" />
                      <path d="M19 6l-1 14H6L5 6" />
                      <path d="M10 11v6M14 11v6" />
                      <path d="M9 6V4h6v2" />
                    </svg>
                  </button>
                </div>
              ))
            )}
          </div>
        </div>
      </aside>

      {/* Center Canvas */}
      <section className={styles.canvas} aria-label="MOROOVA Concierge">
        <header className={styles.topBar}>
          <div>
            <h1 className={styles.topTitle}>MOROOVA Concierge</h1>
            <p className={styles.topSub}>English · Français · العربية · Darija</p>
          </div>
        </header>

        {error ? <div className={styles.error} role="alert">{error}</div> : null}

        <div className={styles.stream}>
          {messages.length === 0 ? (
            <div style={{ margin: "auto", maxWidth: 560, display: "flex", flexDirection: "column", gap: "0.9rem" }}>
              <span className={styles.previewTag}>MOROOVA Private Concierge</span>
              <h2 style={{ fontFamily: "var(--font-display)", fontSize: "clamp(1.9rem, 3vw, 2.5rem)", fontWeight: 500, lineHeight: 1.12 }}>
                How would you like to experience Morocco?
              </h2>
              <p className={styles.topSub} style={{ fontSize: "0.95rem" }}>
                Ask about destinations, stays, transfers, or itineraries. Interactive recommendation cards and
                your live Trip Brief appear here once the AI responds.
              </p>
            </div>
          ) : (
            messages.map((m) =>
              m.sender_type === "customer" ? (
                <div key={m.id} className={styles.userRow}>
                  <div className={styles.userBubble}>{m.content}</div>
                  <span className={styles.userAvatar}>{userInitial}</span>
                </div>
              ) : (
                <div key={m.id} className={styles.aiRow}>
                  <span className={styles.aiAvatar} aria-hidden="true"><BrandStar /></span>
                  <div className={styles.aiBody}>
                    <p className={styles.aiText}>{m.content}</p>
                  </div>
                </div>
              ),
            )
          )}

          {/* Render rich interactive cards ONLY after the LLM returns options */}
          {returnedOptions.length > 0 ? (
            <div className={styles.aiRow}>
              <span className={styles.aiAvatar} aria-hidden="true"><BrandStar /></span>
              <div className={styles.aiBody}>
                <span className={styles.previewTag}>Suggested Options · Select to add to your Trip Brief</span>
                {returnedOptions.map((opt) => {
                  const active = selectedIds.includes(opt.id);
                  return (
                    <div key={opt.id} className={styles.wideCard}>
                      <img src={opt.image} alt={opt.title} className={styles.wideImg} />
                      <div className={styles.wideContent}>
                        <div>
                          <div className={styles.cardTitle}>{opt.title}</div>
                          <div className={styles.cardSub}>{opt.subtitle}</div>
                        </div>
                        <div className={styles.cardFoot}>
                          <span className={styles.cardPrice}>
                            {opt.price > 0 ? `€${opt.price}` : "Price on request"}
                          </span>
                          <button
                            type="button"
                            className={active ? styles.btnSelected : styles.btnAdd}
                            onClick={() => toggleOption(opt.id)}
                          >
                            {active ? "✓ Selected" : "+ Add to Trip"}
                          </button>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          ) : null}
        </div>

        <div className={styles.composerWrap}>
          {notice ? <div className={styles.notice} style={{ marginBottom: "0.5rem" }}>{notice}</div> : null}
          {pendingFiles.length > 0 || voiceNoteUrl ? (
            <div style={{ display: "flex", gap: "0.5rem", marginBottom: "0.5rem", flexWrap: "wrap" }}>
              {pendingFiles.map((f, i) => (
                <span key={`${f}-${i}`} className={styles.previewTag}>{f}</span>
              ))}
              {voiceNoteUrl ? <audio controls src={voiceNoteUrl} style={{ height: 28 }} /> : null}
            </div>
          ) : null}
          <form onSubmit={handleSend} className={styles.composer}>
            <input ref={fileInputRef} type="file" accept=".pdf,image/*" multiple hidden onChange={handleFilePick} />
            <input
              type="text"
              className={styles.composerInput}
              placeholder="Ask MOROOVA to plan, refine, or add activities..."
              value={draft}
              onChange={(e) => setDraft(e.target.value)}
            />
            <button type="button" className={styles.iconBtn} aria-label="Attach PDF or image" onClick={() => fileInputRef.current?.click()}>
              <PaperclipIcon />
            </button>
            <button type="button" className={styles.iconBtn} aria-label="Record voice note" onClick={() => void handleToggleVoice()}>
              <MicIcon />
            </button>
            <button
              type="submit"
              className={`${styles.sendBtn} ${draft.trim() ? styles.sendBtnReady : ""}`}
              disabled={sending}
              aria-label="Send message"
            >
              <SendIcon />
            </button>
          </form>
        </div>
      </section>

      {/* Right Rail: Dynamic Trip Brief (empty until LLM returns options or saved trips exist) */}
      <aside className={styles.briefPane} aria-label="Trip Brief">
        <div className={styles.briefHeader}>
          <div className={styles.briefTitle}>Trip Brief</div>
          <div className={styles.briefSub}>Updates from your conversation</div>
        </div>

        {selectedOptions.length > 0 ? (
          <>
            <span className={styles.countPill}>{selectedOptions.length} items selected</span>
            <div className={styles.timeline}>
              {selectedOptions.map((o) => (
                <div key={o.id} className={styles.dayBlock}>
                  <div className={styles.dayLabel}>Day {o.day} · {o.time}</div>
                  <div className={styles.timelineItems}>
                    <div className={styles.tItem}>
                      <span className={styles.tDotActive} />
                      <div className={styles.tTitle}>{o.title}</div>
                      <div className={styles.tMeta}>Selected</div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
            <div className={styles.summaryBox}>
              <div className={styles.sumTotal} style={{ borderTop: "none", marginTop: 0, paddingTop: 0 }}>
                <span>ESTIMATED TOTAL</span>
                <span>{estimatedTotal > 0 ? `€${estimatedTotal} EUR` : "Pending quote"}</span>
              </div>
            </div>
            <button type="button" className={styles.bookBtn} disabled={saving} onClick={() => void handleReviewBooking()}>
              {saving ? "Saving Trip..." : "Review & Request Booking"}
            </button>
          </>
        ) : trips.length > 0 ? (
          <div className={styles.timeline}>
            {trips.map((t) => (
              <Link key={t.id} href={`/my-trips/${t.id}`} className={styles.summaryBox} style={{ marginTop: 0 }}>
                <span className={styles.tTitle}>{t.title}</span>
                <span className={styles.tMeta}>{t.destination_city || "Morocco"} · {t.party_size} guest(s)</span>
              </Link>
            ))}
          </div>
        ) : (
          <p className={styles.briefSub} style={{ fontSize: "0.86rem", lineHeight: 1.55 }}>
            Nothing is pre-filled. Start chatting with MOROOVA and any options you select will appear here as a live timeline.
          </p>
        )}

        <p className={styles.guarantee} style={{ marginTop: "auto" }}>
          ✓ MOROOVA Booking Guarantee · Explicit approval required before any supplier confirmation.
        </p>
      </aside>
    </div>
  );
}

export default function ConciergePage() {
  return (
    <Suspense fallback={<div className={styles.authPane}>Loading concierge...</div>}>
      <ConciergeWorkspaceInner />
    </Suspense>
  );
}
