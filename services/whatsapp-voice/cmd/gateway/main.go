package main

import (
	"encoding/json"
	"log"
	"net/http"
	"os"
	"time"
)

// VoiceProvider is a replaceable abstraction so MeowCaller can be swapped
// for the official WhatsApp Business Calling API or another telephony gateway
// without rewriting the Python AI backend.
type VoiceProvider interface {
	Name() string
	Healthy() bool
}

type noopProvider struct{}

func (n noopProvider) Name() string  { return "meowcaller-placeholder" }
func (n noopProvider) Healthy() bool { return true }

func main() {
	port := os.Getenv("VOICE_PORT")
	if port == "" {
		port = "8090"
	}

	provider := noopProvider{}

	mux := http.NewServeMux()
	mux.HandleFunc("/health", func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]any{
			"status":    "ok",
			"service":   "moroova-whatsapp-voice-gateway",
			"provider":  provider.Name(),
			"phase":     "scaffold-phase-1",
			"timestamp": time.Now().UTC().Format(time.RFC3339),
		})
	})

	srv := &http.Server{
		Addr:         ":" + port,
		Handler:      mux,
		ReadTimeout:  10 * time.Second,
		WriteTimeout: 10 * time.Second,
		IdleTimeout:  60 * time.Second,
	}

	log.Printf("MOROOVA WhatsApp voice gateway listening on :%s (provider=%s)", port, provider.Name())
	log.Fatal(srv.ListenAndServe())
}
