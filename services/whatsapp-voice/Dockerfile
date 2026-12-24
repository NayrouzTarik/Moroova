FROM golang:1.23-alpine AS builder
WORKDIR /src
COPY go.mod ./
COPY . .
RUN go build -o /out/gateway ./cmd/gateway

FROM alpine:3.20
RUN apk add --no-cache ca-certificates
COPY --from=builder /out/gateway /usr/local/bin/gateway
EXPOSE 8090
ENTRYPOINT ["/usr/local/bin/gateway"]
