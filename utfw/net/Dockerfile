# Owns the box's network: the public internet is reachable, private networks are not.
FROM docker.io/library/alpine:3.22
RUN apk add --no-cache nftables
COPY guard.nft /guard.nft
CMD ["sh", "-c", "nft -f /guard.nft && touch /tmp/ready && exec sleep infinity"]
