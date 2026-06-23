/*
 * Copyright (C) 2019-2024 by Sukchan Lee <acetcom@gmail.com>
 *
 * This file is part of Open5GS.
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU Affero General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <https://www.gnu.org/licenses/>.
 */

#include "nnrf-handler.h"
#include "sbi-path.h"
#include <time.h>
#include <arpa/inet.h>

/* -----------------------------------------------------------------------
<<<<<<< HEAD
 * Stage 3 Token Defense — ECDSA-secp256r1 asymmetric scope token
 *
 * NRF holds PRIVATE key (32 bytes) — only issuer, never shared.
 * AMF and SCP hold PUBLIC key (33 bytes) — verify only, cannot forge.
 *
 * Key files (hex-encoded, auto-generated on first NRF startup):
 *   NRF_PRIVKEY_PATH — private key, read ONLY by NRF process
 *   NRF_PUBKEY_PATH  — public key, read by AMF and SCP
 *
 * Token format: <nf_id>|<sst>|<sd_hex>|<dnn>|<expiry_unix>|<ecdsa_sig_hex>
 *   sig = ecdsa_sign(SHA256(payload))  — 64 bytes = 128 hex chars
 *
 * NSSF policy table — operator-configured mapping of SMF IPv4 to
 *   authorised S-NSSAIs. Simulated as static C table; in production
 *   fetched from NSSF over Nnssf_NSSelection (3GPP TS 29.531).
 * --------------------------------------------------------------------- */
#define NRF_PRIVKEY_PATH \
    "/home/akansha/open5gs/install/etc/open5gs/tls/nrf_scope_private.key"
#define NRF_PUBKEY_PATH \
    "/home/akansha/open5gs/install/etc/open5gs/tls/nrf_scope_public.key"

/* ECC_BYTES = 32 for secp256r1 */
static uint8_t g_nrf_privkey[ECC_BYTES];       /* 32 bytes — NRF only */
static uint8_t g_nrf_pubkey[ECC_BYTES + 1];    /* 33 bytes — shared   */
static bool    g_nrf_keys_loaded = false;

/* Decode two hex chars to one byte. Returns -1 on invalid input. */
static int nrf_hex2byte(const char *h)
{
    int hi, lo;
    if      (h[0] >= '0' && h[0] <= '9') hi = h[0] - '0';
    else if (h[0] >= 'a' && h[0] <= 'f') hi = h[0] - 'a' + 10;
    else if (h[0] >= 'A' && h[0] <= 'F') hi = h[0] - 'A' + 10;
    else return -1;
    if      (h[1] >= '0' && h[1] <= '9') lo = h[1] - '0';
    else if (h[1] >= 'a' && h[1] <= 'f') lo = h[1] - 'a' + 10;
    else if (h[1] >= 'A' && h[1] <= 'F') lo = h[1] - 'A' + 10;
    else return -1;
    return (hi << 4) | lo;
}

/* Read hex-encoded key from file. len = expected byte count. */
static bool nrf_read_key_file(const char *path, uint8_t *out, int len)
{
    FILE *f;
    char buf[200];
    int i, v;
    f = fopen(path, "r");
    if (!f) return false;
    if (!fgets(buf, sizeof(buf), f)) { fclose(f); return false; }
    fclose(f);
    buf[strcspn(buf, "\r\n")] = '\0';
    if ((int)strlen(buf) != len * 2) return false;
    for (i = 0; i < len; i++) {
        v = nrf_hex2byte(buf + i * 2);
        if (v < 0) return false;
        out[i] = (uint8_t)v;
    }
    return true;
}

/* Write bytes as hex line to file. */
static void nrf_write_key_file(const char *path, const uint8_t *data, int len)
{
    FILE *f;
    int i;
    f = fopen(path, "w");
    if (!f) { ogs_error("[ECDSA-NRF] Cannot write %s", path); return; }
    for (i = 0; i < len; i++) fprintf(f, "%02x", data[i]);
    fprintf(f, "\n");
    fclose(f);
}

/* Load keys from files; generate a fresh pair if files are absent.
 * Called once on first token generation. */
void nrf_ensure_keys(void)
{
    if (g_nrf_keys_loaded) return;
    /* Try loading existing keys first (NRF restart case) */
    if (nrf_read_key_file(NRF_PRIVKEY_PATH, g_nrf_privkey, ECC_BYTES) &&
        nrf_read_key_file(NRF_PUBKEY_PATH,  g_nrf_pubkey,  ECC_BYTES + 1)) {
        g_nrf_keys_loaded = true;
        ogs_warn("[ECDSA-NRF] Loaded existing ECDSA scope-token key pair");
        return;
    }
    /* First-ever startup: generate key pair from /dev/urandom */
    if (!ecc_make_key(g_nrf_pubkey, g_nrf_privkey)) {
        ogs_error("[ECDSA-NRF] ecc_make_key() failed"); return;
    }
    nrf_write_key_file(NRF_PRIVKEY_PATH, g_nrf_privkey, ECC_BYTES);
    nrf_write_key_file(NRF_PUBKEY_PATH,  g_nrf_pubkey,  ECC_BYTES + 1);
    g_nrf_keys_loaded = true;
    ogs_warn("[ECDSA-NRF] Generated ECDSA key pair — public key: %s",
             NRF_PUBKEY_PATH);
}

/* NSSF policy is now loaded from nrf.yaml by nrf_context_parse_config().
 * Access via nrf_self()->nssf_policy[] / nrf_self()->num_of_nssf_policy. */

/* Generate an ECDSA-signed scope token for ONE authorised S-NSSAI.
 * Token: <nf_id>|<sst>|<sd_hex>|<dnn>|<expiry_unix>|<ecdsa_sig_hex>
 * sig = ECDSA_secp256r1( SHA256(payload) )  — 64 bytes, 128 hex chars.
=======
 * Stage 3 Token Defense
 *
 * NRF_SCOPE_TOKEN_SECRET  — shared between NRF (issuer), AMF, and SCP
 *   (verifiers). SMF only stores and forwards the opaque token; it never
 *   knows the key and therefore cannot forge one.
 *
 * NSSF policy table — operator configuration mapping SMF IPv4 address
 *   to the S-NSSAIs it is authorised to serve.  In a real deployment this
 *   would be fetched from the NSSF over Nnssf_NSSelection; here we
 *   simulate it with a static C table so the Open5GS prototype compiles
 *   without an NSSF REST call while still measuring realistic latency for
 *   the table-lookup and HMAC-compute steps.
 * --------------------------------------------------------------------- */
#define NRF_SCOPE_TOKEN_SECRET  "OCI_NRF_SCOPE_SECRET_KEY_2024"

static const struct {
    const char *smf_ipv4;
    uint8_t     sst;
    uint32_t    sd;
    const char *dnn;
} nssf_policy[] = {
    { "127.0.0.4",  1, 0x000001, "internet" },   /* SMF-A */
    { "127.0.0.24", 1, 0x000002, "internet" },   /* SMF-B */
};
#define NSSF_POLICY_COUNT \
    (int)(sizeof(nssf_policy) / sizeof(nssf_policy[0]))

/* Generate a signed scope token for ONE authorised S-NSSAI.
 * Format: <nf_id>|<sst>|<sd_hex>|<dnn>|<expiry_unix>|<hmac_sha256_hex>
>>>>>>> cdb5f7c6b42ca7163f0ccc35e94cc3f7b61afbf8
 * Caller must ogs_free() the returned string. Returns NULL on error. */
static char *nrf_generate_scope_token(
        const char *nf_id, uint8_t sst, uint32_t sd, const char *dnn)
{
    char payload[512];
<<<<<<< HEAD
    char token[700];
    /* sig = 64 bytes (ECC_BYTES*2); sig_hex = 128 chars + null */
    uint8_t hash[OGS_SHA256_DIGEST_SIZE];   /* 32 bytes */
    uint8_t sig[ECC_BYTES * 2];             /* 64 bytes */
    char    sig_hex[ECC_BYTES * 4 + 1];     /* 128 chars + null */
    time_t  expiry;
    int     k;

    nrf_ensure_keys();
    if (!g_nrf_keys_loaded) return NULL;

    expiry = time(NULL) + 3600; /* 10s for expiry experiment — change back to 3600 after */
=======
    char token[600];
    uint8_t mac[OGS_SHA256_DIGEST_SIZE];
    char mac_hex[OGS_SHA256_DIGEST_SIZE * 2 + 1];
    time_t expiry;
    int k;

    expiry = time(NULL) + 3600; /* 1-hour validity */
>>>>>>> cdb5f7c6b42ca7163f0ccc35e94cc3f7b61afbf8
    snprintf(payload, sizeof(payload),
             "%s|%u|%06x|%s|%ld",
             nf_id, (unsigned)sst, (unsigned)sd,
             dnn ? dnn : "internet", (long)expiry);

<<<<<<< HEAD
    /* SHA-256 hash the payload, then ECDSA-sign the hash */
    ogs_sha256((const uint8_t *)payload, (uint32_t)strlen(payload), hash);

    if (!ecdsa_sign(g_nrf_privkey, hash, sig)) {
        ogs_error("[ECDSA-NRF] ecdsa_sign() failed"); return NULL;
    }

    /* Encode 64-byte signature as 128 hex chars */
    for (k = 0; k < ECC_BYTES * 2; k++)
        snprintf(sig_hex + k * 2, 3, "%02x", sig[k]);
    sig_hex[ECC_BYTES * 4] = '\0';

    snprintf(token, sizeof(token), "%s|%s", payload, sig_hex);
=======
    ogs_hmac_sha256(
        (const uint8_t *)NRF_SCOPE_TOKEN_SECRET,
        (uint32_t)strlen(NRF_SCOPE_TOKEN_SECRET),
        (const uint8_t *)payload, (uint32_t)strlen(payload),
        mac, OGS_SHA256_DIGEST_SIZE);

    for (k = 0; k < OGS_SHA256_DIGEST_SIZE; k++)
        snprintf(mac_hex + k * 2, 3, "%02x", mac[k]);

    snprintf(token, sizeof(token), "%s|%s", payload, mac_hex);
>>>>>>> cdb5f7c6b42ca7163f0ccc35e94cc3f7b61afbf8
    return ogs_strdup(token);
}

static int discover_handler(
        int status, ogs_sbi_response_t *response, void *data);
static void handle_nf_discover_search_result(
        OpenAPI_search_result_t *SearchResult);

/**
 * Handles NF registration in NRF. Validates the PLMN-ID against configured
 * serving PLMN-IDs and registers the NF instance if valid.
 *
 * @param nf_instance The NF instance being registered.
 * @param stream The SBI stream for communication.
 * @param recvmsg The received SBI message.
 * @return true if registration is successful; otherwise, false.
 */
bool nrf_nnrf_handle_nf_register(ogs_sbi_nf_instance_t *nf_instance,
        ogs_sbi_stream_t *stream, ogs_sbi_message_t *recvmsg)
{
    int status;
    ogs_sbi_response_t *response = NULL;
    char *nrf_scope_token = NULL;

    OpenAPI_nf_profile_t *NFProfile = NULL;

    OpenAPI_lnode_t *node = NULL;
    bool plmn_valid = false;
    int i;

    ogs_assert(nf_instance);
    ogs_assert(stream);
    ogs_assert(recvmsg);

    NFProfile = recvmsg->NFProfile;
    if (!NFProfile) {
        ogs_error("No NFProfile");
        ogs_assert(true ==
            ogs_sbi_server_send_error(stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                recvmsg, "No NFProfile", NULL, NULL));
        return false;
    }

    if (!NFProfile->nf_instance_id) {
        ogs_error("No NFProfile.NFInstanceId");
        ogs_assert(true ==
            ogs_sbi_server_send_error(
                stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                recvmsg, "No NFProfile.NFInstanceId", NULL, NULL));
        return false;
    }

    if (!NFProfile->nf_type) {
        ogs_error("No NFProfile.NFType");
        ogs_assert(true ==
            ogs_sbi_server_send_error(
                stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                recvmsg, "No NFProfile.NFType", NULL, NULL));
        return false;
    }

    if (!NFProfile->nf_status) {
        ogs_error("No NFProfile.NFStatus");
        ogs_assert(true ==
            ogs_sbi_server_send_error(
                stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                recvmsg, "No NFProfile.NFStatus", NULL, NULL));
        return false;
    }

    /* Validate the PLMN-ID against configured serving PLMN-IDs */
    if (NFProfile->plmn_list) {
        /* Set PLMN status to invalid */
        plmn_valid = false;

        if (ogs_local_conf()->num_of_serving_plmn_id > 0 && NFProfile->plmn_list) {
            OpenAPI_list_for_each(NFProfile->plmn_list, node) {
                OpenAPI_plmn_id_t *PlmnId = node->data;
                if (PlmnId == NULL) {
                    continue;
                }
                for (i = 0; i < ogs_local_conf()->num_of_serving_plmn_id; i++) {
                    if (ogs_sbi_compare_plmn_list(
                                &ogs_local_conf()->serving_plmn_id[i],
                                PlmnId) == true) {
                        plmn_valid = true;
                        break;
                    }
                }
                if (plmn_valid) {
                    break;
                }
            }
        }

        /* Reject the registration if PLMN-ID is invalid */
        if (!plmn_valid) {
            ogs_error("PLMN-ID in NFProfile is not allowed");
            ogs_assert(true == ogs_sbi_server_send_error(
                stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST, recvmsg,
                "PLMN-ID not allowed", NULL, NULL));
            return false;
        }
    }

    ogs_nnrf_nfm_handle_nf_profile(nf_instance, NFProfile);

    /* ------------------------------------------------------------------
     * Stage 3 — NSSF-backed scope token issuance
     *
     * For SMF registrations, consult the simulated NSSF policy table.
     * Only issue a scope token for S-NSSAIs the SMF is *authorised* to
     * serve according to operator policy.  If the SMF injected a foreign
     * S-NSSAI into its NRF profile (NRF-poisoning bypass), the policy
     * check rejects it and no token is issued for that slice.
     * Latency of this step is logged (µs) for paper metrics.
     * ------------------------------------------------------------------ */
    if (nf_instance->nf_type == OpenAPI_nf_type_SMF &&
            nf_instance->id && nf_instance->num_of_ipv4 > 0) {
        /* All declarations at block top (C89) */
        struct timespec ts0, ts1;
        char smf_ip[INET_ADDRSTRLEN];
        ogs_sbi_nf_info_t *nf_info = NULL;
        long ns;

        memset(smf_ip, 0, sizeof(smf_ip));
        clock_gettime(CLOCK_MONOTONIC, &ts0);
        inet_ntop(AF_INET,
                  &nf_instance->ipv4[0]->sin.sin_addr,
                  smf_ip, sizeof(smf_ip));

        ogs_list_for_each(&nf_instance->nf_info_list, nf_info) {
            ogs_sbi_smf_info_t *smf_info = NULL;
            int si, pi;
            bool authorised;
            uint8_t  c_sst;
            uint32_t c_sd;
            const char *c_dnn;

            if (nf_info->nf_type != OpenAPI_nf_type_SMF) continue;
            smf_info = &nf_info->smf;
            for (si = 0; si < smf_info->num_of_slice; si++) {
                c_sst = smf_info->slice[si].s_nssai.sst;
                c_sd  = smf_info->slice[si].s_nssai.sd.v;
                c_dnn = NULL;
                if (smf_info->slice[si].num_of_dnn > 0)
                    c_dnn = smf_info->slice[si].dnn[0];
                if (!c_dnn) c_dnn = "internet";

                authorised = false;
<<<<<<< HEAD
                for (pi = 0; pi < nrf_self()->num_of_nssf_policy; pi++) {
                    if (strcmp(nrf_self()->nssf_policy[pi].smf_addr,
                               smf_ip) == 0 &&
                            nrf_self()->nssf_policy[pi].sst == c_sst &&
                            nrf_self()->nssf_policy[pi].sd  == c_sd) {
=======
                for (pi = 0; pi < NSSF_POLICY_COUNT; pi++) {
                    if (strcmp(nssf_policy[pi].smf_ipv4, smf_ip) == 0 &&
                            nssf_policy[pi].sst == c_sst &&
                            nssf_policy[pi].sd  == c_sd) {
>>>>>>> cdb5f7c6b42ca7163f0ccc35e94cc3f7b61afbf8
                        authorised = true;
                        break;
                    }
                }

                if (authorised) {
                    ogs_warn("[NSSF-NRF] AUTHORISED: SMF %s claims "
                             "S-NSSAI %u:%06x — issuing scope token",
                             smf_ip, (unsigned)c_sst, (unsigned)c_sd);
                    if (nrf_scope_token) ogs_free(nrf_scope_token);
                    nrf_scope_token = nrf_generate_scope_token(
                            nf_instance->id, c_sst, c_sd, c_dnn);
                } else {
                    ogs_warn("[NSSF-NRF] DENIED: SMF %s claimed "
                             "S-NSSAI %u:%06x — NOT in operator policy "
                             "(NRF-poisoning detected, no token issued)",
                             smf_ip, (unsigned)c_sst, (unsigned)c_sd);
                }
            }
        }

        clock_gettime(CLOCK_MONOTONIC, &ts1);
        ns = (ts1.tv_sec - ts0.tv_sec) * 1000000000L +
             (ts1.tv_nsec - ts0.tv_nsec);
        ogs_warn("[NSSF-NRF] Policy-check+token latency: %ld ns (%.2f µs) "
                 "token=%s",
                 ns, (double)ns / 1000.0,
                 nrf_scope_token ? nrf_scope_token : "none");
    }

    ogs_sbi_client_associate(nf_instance);

    switch (nf_instance->nf_type) {
    case OpenAPI_nf_type_SEPP:
        ogs_sbi_self()->sepp_instance = nf_instance;
        break;
    case OpenAPI_nf_type_SCP:
        ogs_sbi_self()->scp_instance = nf_instance;
        break;
    default:
        break;
    }

    /*
     * TS29.510
     * Table 6.1.6.2.2-1: Definition of type NFProfile
     * If not provided, the PLMN of the NRF are assumed for the NF.
     */
    if (ogs_local_conf()->num_of_serving_plmn_id &&
            NFProfile->plmn_list == NULL) {
        /* NRF has PLMN and NF does NOT have PLMN,
         * so, copy NRF PLMN to NF PLMN */
        memcpy(nf_instance->plmn_id, ogs_local_conf()->serving_plmn_id,
                sizeof(nf_instance->plmn_id));
        nf_instance->num_of_plmn_id = ogs_local_conf()->num_of_serving_plmn_id;
    }

    if (OGS_FSM_CHECK(&nf_instance->sm, nrf_nf_state_will_register)) {
        recvmsg->http.location = recvmsg->h.uri;
        status = OGS_SBI_HTTP_STATUS_CREATED;
    } else if (OGS_FSM_CHECK(&nf_instance->sm, nrf_nf_state_registered)) {
        status = OGS_SBI_HTTP_STATUS_OK;
    } else
        ogs_assert_if_reached();

    /* NRF uses pre-configured heartbeat if NFs did not send it */
    if (NFProfile->is_heart_beat_timer == false)
        nf_instance->time.heartbeat_interval =
            ogs_local_conf()->time.nf_instance.heartbeat_interval;

    /*
     * TS29.510
     * Annex B (normative):NF Profile changes in NFRegister and NFUpdate
     * (NF Profile Complete Replacement) responses
     */
    if (NFProfile->is_nf_profile_changes_support_ind == true &&
        NFProfile->nf_profile_changes_support_ind == true) {

        OpenAPI_nf_profile_t NFProfileChanges;
        ogs_sbi_message_t sendmsg;

        OpenAPI_plmn_id_t *PlmnId = NULL;
        OpenAPI_lnode_t *node = NULL;

        memset(&NFProfileChanges, 0, sizeof(NFProfileChanges));
        NFProfileChanges.nf_instance_id = NFProfile->nf_instance_id;
        NFProfileChanges.nf_type = NFProfile->nf_type;
        NFProfileChanges.nf_status = NFProfile->nf_status;
        if (NFProfile->is_heart_beat_timer == false) {
            if (nf_instance->time.heartbeat_interval) {
                NFProfileChanges.is_heart_beat_timer = true;
                NFProfileChanges.heart_beat_timer =
                    nf_instance->time.heartbeat_interval;
            }
        }
        NFProfileChanges.is_nf_profile_changes_ind = true;
        NFProfileChanges.nf_profile_changes_ind = true;

        if (ogs_local_conf()->num_of_serving_plmn_id &&
                NFProfile->plmn_list == NULL) {
            OpenAPI_list_t *PlmnIdList = NULL;

            PlmnIdList = OpenAPI_list_create();
            ogs_assert(PlmnIdList);

            for (i = 0; i < ogs_local_conf()->num_of_serving_plmn_id; i++) {
                PlmnId = ogs_sbi_build_plmn_id(
                        &ogs_local_conf()->serving_plmn_id[i]);
                ogs_assert(PlmnId);
                OpenAPI_list_add(PlmnIdList, PlmnId);
            }

            if (PlmnIdList->count)
                NFProfileChanges.plmn_list = PlmnIdList;
            else
                OpenAPI_list_free(PlmnIdList);
        }

        memset(&sendmsg, 0, sizeof(sendmsg));
        sendmsg.http.location = recvmsg->http.location;
        sendmsg.NFProfile = &NFProfileChanges;

        response = ogs_sbi_build_response(&sendmsg, status);

        OpenAPI_list_for_each(NFProfileChanges.plmn_list, node) {
            PlmnId = node->data;
            if (PlmnId)
                ogs_sbi_free_plmn_id(PlmnId);
        }
        OpenAPI_list_free(NFProfileChanges.plmn_list);

    } else {

        if (NFProfile->is_heart_beat_timer == false) {
            if (nf_instance->time.heartbeat_interval) {
                NFProfile->is_heart_beat_timer = true;
                NFProfile->heart_beat_timer =
                    nf_instance->time.heartbeat_interval;
            }
        }

        response = ogs_sbi_build_response(recvmsg, status);

    }

    ogs_assert(response);

    /* Attach the NRF-issued scope token so the registering SMF can store
     * and later forward it in OCI headers for AMF/SCP verification. */
    if (nrf_scope_token) {
        ogs_sbi_header_set(response->http.headers,
                           "Nrf-Scope-Token", nrf_scope_token);
        ogs_warn("[NSSF-NRF] Nrf-Scope-Token attached to registration "
                 "response for NF [%.36s]", nf_instance->id);
        ogs_free(nrf_scope_token);
    }

    ogs_assert(true == ogs_sbi_server_send_response(stream, response));

    return true;
}

bool nrf_nnrf_handle_nf_update(ogs_sbi_nf_instance_t *nf_instance,
        ogs_sbi_stream_t *stream, ogs_sbi_message_t *recvmsg)
{
    ogs_sbi_response_t *response = NULL;
    OpenAPI_list_t *PatchItemList = NULL;
    OpenAPI_lnode_t *node;

    ogs_assert(nf_instance);
    ogs_assert(stream);
    ogs_assert(recvmsg);

    cJSON *plmn_array = NULL, *plmn_item = NULL;
    bool plmn_valid = false;
    int i;

    SWITCH(recvmsg->h.method)
    CASE(OGS_SBI_HTTP_METHOD_PUT)
        return nrf_nnrf_handle_nf_register(
                nf_instance, stream, recvmsg);

    CASE(OGS_SBI_HTTP_METHOD_PATCH)
        PatchItemList = recvmsg->PatchItemList;
        if (!PatchItemList) {
            ogs_error("No PatchItemList Array");
            ogs_assert(true ==
                ogs_sbi_server_send_error(
                    stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                    recvmsg, "No PatchItemList", NULL, NULL));
            return false;
        }

        /* Iterate through the PatchItemList */
        OpenAPI_list_for_each(PatchItemList, node) {
            OpenAPI_patch_item_t *patch_item = node->data;
            if (!patch_item) {
                ogs_error("No PatchItem");
                ogs_assert(true == ogs_sbi_server_send_error(
                    stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST, recvmsg,
                    "No PatchItem", NULL, NULL));
                return false;
            }

            if (patch_item->op != OpenAPI_patch_operation_replace) {
                ogs_error("Unknown PatchItem.Operation [%s]",
                        OpenAPI_patch_operation_ToString(patch_item->op));
                continue;
            }

            SWITCH(patch_item->path)
            CASE(OGS_SBI_PATCH_PATH_NF_STATUS)
                break;
            CASE(OGS_SBI_PATCH_PATH_LOAD)
                break;
            CASE(OGS_SBI_PATCH_PATH_PLMN_LIST)
                /* Ensure the value is not null and is a valid JSON array */
                if (patch_item->value && patch_item->value->json) {
                    /* Set PLMN status to invalid */
                    plmn_valid = false;

                    plmn_array = patch_item->value->json;
                    if (!cJSON_IsArray(plmn_array)) {
                        ogs_error("Value for /plmnList is not a JSON array");
                        ogs_assert(true == ogs_sbi_server_send_error(
                            stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST, recvmsg,
                            "Invalid value for /plmnList", NULL, NULL));
                        return false;
                    }

                    /* Clear existing PLMN data in nf_instance */
                    memset(nf_instance->plmn_id, 0,
                            sizeof(nf_instance->plmn_id));
                    nf_instance->num_of_plmn_id = 0;

                    /* Iterate through the JSON array of PLMN IDs */
                    cJSON_ArrayForEach(plmn_item, plmn_array) {
                        OpenAPI_plmn_id_t plmn_id;
                        memset(&plmn_id, 0, sizeof(plmn_id));

                        if (nf_instance->num_of_plmn_id >=
                                OGS_ARRAY_SIZE(nf_instance->plmn_id)) {
                            ogs_error("Exceeded maximum number of PLMN IDs");
                            ogs_assert(true == ogs_sbi_server_send_error(
                                stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                                recvmsg,
                                "Too many PLMN IDs", NULL, NULL));
                            return false;
                        }

                        /* Parse the PLMN item */
                        plmn_id.mcc = cJSON_GetObjectItem(plmn_item, "mcc")
                                           ? cJSON_GetStringValue(
                                                 cJSON_GetObjectItem(
                                                     plmn_item, "mcc"))
                                           : NULL;
                        plmn_id.mnc = cJSON_GetObjectItem(plmn_item, "mnc")
                                           ? cJSON_GetStringValue(
                                                 cJSON_GetObjectItem(
                                                     plmn_item, "mnc"))
                                           : NULL;

                        if (!plmn_id.mcc || !plmn_id.mnc) {
                            ogs_error(
                                "Invalid PLMN item in /plmnList update");
                            ogs_assert(true ==
                                       ogs_sbi_server_send_error(
                                           stream,
                                           OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                                           recvmsg,
                                           "Invalid PLMN item", NULL,
                                           NULL));
                            return false;
                        }

                        /*
                         * Convert OpenAPI_plmn_id_t to ogs_plmn_id_t
                         * and store in nf_instance
                         */
                        ogs_sbi_parse_plmn_id(
                                &nf_instance->
                                    plmn_id[nf_instance->num_of_plmn_id],
                                &plmn_id);
                        nf_instance->num_of_plmn_id++;

                        /* Compare with the serving PLMN list */
                        for (i = 0;
                             i < ogs_local_conf()->num_of_serving_plmn_id;
                             i++) {
                            if (ogs_sbi_compare_plmn_list(
                                        &ogs_local_conf()->serving_plmn_id[i],
                                        &plmn_id) == true) {
                                plmn_valid = true;
                                break;
                            }
                        }
                        if (plmn_valid) {
                            break;
                        }
                    }

                    /* Reject the update if PLMN-ID is invalid */
                    if (!plmn_valid) {
                        ogs_error("PLMN-ID in NFProfile update is not allowed");
                        ogs_assert(true == ogs_sbi_server_send_error(
                            stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST, recvmsg,
                            "PLMN-ID not allowed", NULL, NULL));
                        return false;
                    }
                }
                break;
            DEFAULT
                ogs_error("Unknown PatchItem.Path [%s]", patch_item->path);
            END
        }

        response = ogs_sbi_build_response(
                recvmsg, OGS_SBI_HTTP_STATUS_NO_CONTENT);
        ogs_assert(response);
        ogs_assert(true == ogs_sbi_server_send_response(stream, response));
        break;

    DEFAULT
        ogs_error("[%s] Invalid HTTP method [%s]",
                nf_instance->id, recvmsg->h.method);
        ogs_assert_if_reached();
    END

    return true;
}

bool nrf_nnrf_handle_nf_status_subscribe(
        ogs_sbi_stream_t *stream, ogs_sbi_message_t *recvmsg)
{
    bool rc;
    int status;
    ogs_sbi_response_t *response = NULL;
    OpenAPI_subscription_data_t *SubscriptionData = NULL;
    OpenAPI_subscr_cond_t *SubscrCond = NULL;
    ogs_sbi_subscription_data_t *subscription_data = NULL;
    ogs_sbi_client_t *client = NULL;
    OpenAPI_uri_scheme_e scheme = OpenAPI_uri_scheme_NULL;
    char *fqdn = NULL;
    uint16_t fqdn_port = 0;
    ogs_sockaddr_t *addr = NULL, *addr6 = NULL;

    ogs_sbi_server_t *server = NULL;
    ogs_sbi_header_t header;

    ogs_uuid_t uuid;
    char id[OGS_UUID_FORMATTED_LENGTH + 1];

    ogs_assert(stream);
    ogs_assert(recvmsg);

    if (recvmsg->h.resource.component[1]) {
        ogs_error("Invalid POST Format [%s]",
                recvmsg->h.resource.component[1]);
        ogs_assert(true ==
            ogs_sbi_server_send_error(stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                recvmsg, "Invalid POST Format",
                recvmsg->h.resource.component[1], NULL));
        return false;
    }

    SubscriptionData = recvmsg->SubscriptionData;
    if (!SubscriptionData) {
        ogs_assert(true ==
            ogs_sbi_server_send_error(stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                recvmsg, "No SubscriptionData", NULL, NULL));
        return false;
    }

    if (!SubscriptionData->nf_status_notification_uri) {
        ogs_error("No nfStatusNotificationUri");
        ogs_assert(true ==
            ogs_sbi_server_send_error(
                stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                recvmsg, "No SubscriptionData", "NFStatusNotificationURL",
                NULL));
        return false;
    }

    ogs_uuid_get(&uuid);
    ogs_uuid_format(id, &uuid);

    subscription_data = ogs_sbi_subscription_data_add();
    ogs_assert(subscription_data);

    ogs_sbi_subscription_data_set_id(subscription_data, id);
    ogs_assert(subscription_data->id);

    subscription_data->req_nf_type = SubscriptionData->req_nf_type;
    if (SubscriptionData->req_nf_instance_id) {
        subscription_data->req_nf_instance_id =
            ogs_strdup(SubscriptionData->req_nf_instance_id);
        if (!subscription_data->req_nf_instance_id) {
            ogs_error("ogs_strdup() failed");
            ogs_sbi_subscription_data_remove(subscription_data);
            return false;
        }
    }

    if (SubscriptionData->subscription_id) {
        ogs_warn("[%s] NF should not send SubscriptionID",
                SubscriptionData->subscription_id);
        ogs_free(SubscriptionData->subscription_id);
    }
    SubscriptionData->subscription_id = ogs_strdup(subscription_data->id);
    if (!SubscriptionData->subscription_id) {
        ogs_error("ogs_strdup() failed");
        ogs_sbi_subscription_data_remove(subscription_data);
        return false;
    }

    if (SubscriptionData->requester_features) {
        subscription_data->requester_features =
            ogs_uint64_from_string_hexadecimal(
                    SubscriptionData->requester_features);

        /* No need to send SubscriptionData->requester_features to the NF */
        ogs_free(SubscriptionData->requester_features);
        SubscriptionData->requester_features = NULL;
    } else {
        subscription_data->requester_features = 0;
    }

    OGS_SBI_FEATURES_SET(subscription_data->nrf_supported_features,
            OGS_SBI_NNRF_NFM_SERVICE_MAP);
    SubscriptionData->nrf_supported_features =
        ogs_uint64_to_string(subscription_data->nrf_supported_features);
    if (!SubscriptionData->nrf_supported_features) {
        ogs_error("ogs_strdup() failed");
        ogs_sbi_subscription_data_remove(subscription_data);
        return false;
    }

    SubscrCond = SubscriptionData->subscr_cond;
    if (SubscrCond) {

    /* Issue #2630 : The format of subscrCond is invalid. Must be 'oneOf'. */
        if (SubscrCond->nf_type && SubscrCond->service_name) {
            ogs_error("SubscrCond must be 'oneOf'");
            ogs_sbi_subscription_data_remove(subscription_data);
            return false;
        }

        if (SubscrCond->nf_type)
            subscription_data->subscr_cond.nf_type = SubscrCond->nf_type;
        else if (SubscrCond->service_name)
            subscription_data->subscr_cond.service_name =
                ogs_strdup(SubscrCond->service_name);
        else if (SubscrCond->nf_instance_id)
            subscription_data->subscr_cond.nf_instance_id = 
                ogs_strdup(SubscrCond->nf_instance_id);
        else {
            ogs_error("No SubscrCond");
            ogs_sbi_subscription_data_remove(subscription_data);
            return false;
        }
    }

    subscription_data->notification_uri =
            ogs_strdup(SubscriptionData->nf_status_notification_uri);
    ogs_assert(subscription_data->notification_uri);

    rc = ogs_sbi_getaddr_from_uri(&scheme, &fqdn, &fqdn_port, &addr, &addr6,
            subscription_data->notification_uri);
    if (rc == false || scheme == OpenAPI_uri_scheme_NULL) {
        ogs_assert(true ==
            ogs_sbi_server_send_error(
                stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                recvmsg, "Invalid URI", subscription_data->notification_uri,
                NULL));
        ogs_sbi_subscription_data_remove(subscription_data);
        return false;
    }

    client = ogs_sbi_client_find(scheme, fqdn, fqdn_port, addr, addr6);
    if (!client) {
        ogs_debug("%s: ogs_sbi_client_add()", OGS_FUNC);
        client = ogs_sbi_client_add(scheme, fqdn, fqdn_port, addr, addr6);
        ogs_assert(client);
    }
    OGS_SBI_SETUP_CLIENT(subscription_data, client);

    ogs_free(fqdn);
    ogs_freeaddrinfo(addr);
    ogs_freeaddrinfo(addr6);

    /*
     * The NRF validity is initially set in configuration.
     */
    subscription_data->validity_duration =
        ogs_time_from_sec(
                ogs_local_conf()->time.subscription.validity_duration);

    if (subscription_data->validity_duration) {
        SubscriptionData->validity_time = ogs_sbi_localtime_string(
            ogs_time_now() + subscription_data->validity_duration);
        ogs_assert(SubscriptionData->validity_time);

        if (!subscription_data->t_validity) {
            subscription_data->t_validity =
                ogs_timer_add(ogs_app()->timer_mgr,
                    nrf_timer_subscription_validity, subscription_data);
            ogs_assert(subscription_data->t_validity);
        }
        ogs_timer_start(subscription_data->t_validity,
                subscription_data->validity_duration);
    }

    ogs_info("[%s] Subscription created until %s "
            "[duration:%lld,validity:%d.%06d]",
            subscription_data->id,
            SubscriptionData->validity_time,
            (long long)subscription_data->validity_duration,
            (int)ogs_time_sec(subscription_data->validity_duration),
            (int)ogs_time_usec(subscription_data->validity_duration));

    /* Location */
    server = ogs_sbi_server_from_stream(stream);
    ogs_assert(server);

    memset(&header, 0, sizeof(header));
    header.service.name = (char *)OGS_SBI_SERVICE_NAME_NNRF_NFM;
    header.api.version = (char *)OGS_SBI_API_V1;
    header.resource.component[0] =
        (char *)OGS_SBI_RESOURCE_NAME_SUBSCRIPTIONS;
    header.resource.component[1] = subscription_data->id;

    recvmsg->http.location = ogs_sbi_server_uri(server, &header);

    status = OGS_SBI_HTTP_STATUS_CREATED;

    response = ogs_sbi_build_response(recvmsg, status);
    ogs_assert(response);
    ogs_assert(true == ogs_sbi_server_send_response(stream, response));

    if (recvmsg->http.location)
        ogs_free(recvmsg->http.location);

    return true;
}

bool nrf_nnrf_handle_nf_status_update(
        ogs_sbi_stream_t *stream, ogs_sbi_message_t *recvmsg)
{
    ogs_sbi_response_t *response = NULL;

    OpenAPI_list_t *PatchItemList = NULL;
    OpenAPI_lnode_t *node;

    ogs_sbi_message_t sendmsg;
    OpenAPI_subscription_data_t SubscriptionData;
    char *validity_time = NULL;

    ogs_sbi_subscription_data_t *subscription_data = NULL;

    ogs_time_t time, validity;

    ogs_assert(stream);
    ogs_assert(recvmsg);

    memset(&SubscriptionData, 0, sizeof(SubscriptionData));

    if (!recvmsg->h.resource.component[1]) {
        ogs_error("No SubscriptionId");
        ogs_assert(true ==
            ogs_sbi_server_send_error(stream,
                OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                recvmsg, "No SubscriptionId", NULL, NULL));
        return false;
    }

    subscription_data = ogs_sbi_subscription_data_find(
            recvmsg->h.resource.component[1]);
    if (!subscription_data) {
        ogs_error("[%s] Not found", recvmsg->h.resource.component[1]);
        ogs_assert(true ==
            ogs_sbi_server_send_error(stream,
                OGS_SBI_HTTP_STATUS_NOT_FOUND,
                recvmsg, "Not found", recvmsg->h.resource.component[1],
                NULL));
        return false;
    }
    ogs_assert(subscription_data->id);

    PatchItemList = recvmsg->PatchItemList;
    if (!PatchItemList) {
        ogs_error("[%s] No PatchItemList Array", subscription_data->id);
        ogs_assert(true ==
            ogs_sbi_server_send_error(
                stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                recvmsg, "No PatchItemList", subscription_data->id,
                NULL));
        return false;
    }

    OpenAPI_list_for_each(PatchItemList, node) {
        OpenAPI_patch_item_t *patch_item = node->data;
        if (!patch_item) {
            ogs_error("No PatchItem");
            ogs_assert(true ==
                ogs_sbi_server_send_error(stream,
                    OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                    recvmsg, "No PatchItem", NULL, NULL));
            return false;
        }

        if (patch_item->op != OpenAPI_patch_operation_replace) {
            ogs_error("Unknown PatchItem.Operation [%s]",
                    OpenAPI_patch_operation_ToString(patch_item->op));
            continue;
        }

        SWITCH(patch_item->path)
        CASE(OGS_SBI_PATCH_PATH_VALIDITY_TIME)
            if (patch_item->value && patch_item->value->json)
                validity_time =
                    cJSON_GetStringValue(patch_item->value->json);
            break;
        DEFAULT
            ogs_error("Unknown PatchItem.Path [%s]", patch_item->path);
        END
    }

    if (!validity_time) {
        ogs_error("[%s] No validityTime", subscription_data->id);
        ogs_assert(true ==
            ogs_sbi_server_send_error(
                stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                recvmsg, "No validityTime", subscription_data->id,
                NULL));
        return false;
    }

    if (ogs_sbi_time_from_string(&time, validity_time) == false) {
        ogs_error("[%s] Subscription updated until %s [parser error]",
                subscription_data->id, validity_time);
        ogs_assert(true ==
            ogs_sbi_server_send_error(
                stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                recvmsg, "parse error", subscription_data->id,
                validity_time));
        return false;
    }

    validity = time - ogs_time_now();
    if (validity < 0) {
        ogs_error("[%s] Subscription updated until %s [validity:%d.%06d]",
                subscription_data->id, validity_time,
                (int)ogs_time_sec(validity), (int)ogs_time_usec(validity));
        ogs_assert(true ==
            ogs_sbi_server_send_error(
                stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                recvmsg, "invalid validity", subscription_data->id,
                validity_time));
        return false;
    }

    /*
     * The NRF validity is updated if NF sent the PATCH Request.
     */
    subscription_data->validity_duration =
        /* Normalize seconds */
        ogs_time_from_sec(ogs_time_to_sec(validity));

    if (!subscription_data->t_validity) {
        subscription_data->t_validity =
            ogs_timer_add(ogs_app()->timer_mgr,
                nrf_timer_subscription_validity, subscription_data);
        ogs_assert(subscription_data->t_validity);
    }
    ogs_timer_start(subscription_data->t_validity,
            subscription_data->validity_duration);

    ogs_info("[%s] Subscription updated until %s "
            "[duration:%lld,validity:%d.%06d]",
            subscription_data->id, validity_time,
            (long long)subscription_data->validity_duration,
            (int)ogs_time_sec(subscription_data->validity_duration),
            (int)ogs_time_usec(subscription_data->validity_duration));

    /* To send SubscriptionData to the NF */
    memset(&sendmsg, 0, sizeof(sendmsg));

#if 0 /* Use HTTP_STATUS_NO_CONTENT(204) instead of HTTP_STATUS_OK(200) */
    sendmsg.SubscriptionData = &SubscriptionData;

    /* Mandatory */
    SubscriptionData.nf_status_notification_uri =
        subscription_data->notification_uri;

    /* Validity Time */
    SubscriptionData.validity_time = ogs_sbi_localtime_string(
        ogs_time_now() + subscription_data->validity_duration);
    ogs_assert(SubscriptionData.validity_time);

    response = ogs_sbi_build_response(&sendmsg, OGS_SBI_HTTP_STATUS_OK);
#else
    response = ogs_sbi_build_response(&sendmsg, OGS_SBI_HTTP_STATUS_NO_CONTENT);
#endif
    ogs_assert(response);
    ogs_assert(true == ogs_sbi_server_send_response(stream, response));

    ogs_free(SubscriptionData.validity_time);

    return true;
}

bool nrf_nnrf_handle_nf_status_unsubscribe(
        ogs_sbi_stream_t *stream, ogs_sbi_message_t *recvmsg)
{
    ogs_sbi_response_t *response = NULL;
    ogs_sbi_subscription_data_t *subscription_data = NULL;

    ogs_assert(stream);
    ogs_assert(recvmsg);

    if (!recvmsg->h.resource.component[1]) {
        ogs_error("No SubscriptionId");
        ogs_assert(true ==
            ogs_sbi_server_send_error(stream,
                OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                recvmsg, "No SubscriptionId", NULL, NULL));
        return false;
    }

    subscription_data = ogs_sbi_subscription_data_find(
            recvmsg->h.resource.component[1]);
    if (!subscription_data) {
        ogs_error("[%s] Not found", recvmsg->h.resource.component[1]);
        ogs_assert(true ==
            ogs_sbi_server_send_error(stream,
                OGS_SBI_HTTP_STATUS_NOT_FOUND,
                recvmsg, "Not found", recvmsg->h.resource.component[1],
                NULL));
        return false;
    }

    ogs_assert(subscription_data->id);
    ogs_sbi_subscription_data_remove(subscription_data);

    response = ogs_sbi_build_response(
            recvmsg, OGS_SBI_HTTP_STATUS_NO_CONTENT);
    ogs_assert(response);
    ogs_assert(true == ogs_sbi_server_send_response(stream, response));

    return true;
}

bool nrf_nnrf_handle_nf_list_retrieval(
        ogs_sbi_stream_t *stream, ogs_sbi_message_t *recvmsg)
{
    ogs_sbi_message_t sendmsg;
    ogs_sbi_server_t *server = NULL;
    ogs_sbi_response_t *response = NULL;
    ogs_sbi_nf_instance_t *nf_instance = NULL;
    int i = 0;

    ogs_sbi_links_t *links = NULL;
    OpenAPI_lnode_t *node = NULL;

    ogs_assert(stream);
    server = ogs_sbi_server_from_stream(stream);
    ogs_assert(recvmsg);

    links = ogs_calloc(1, sizeof(*links));
    ogs_assert(links);

    links->items = OpenAPI_list_create();
    ogs_assert(links->items);

    links->self = ogs_sbi_server_uri(server, &recvmsg->h);

    i = 0;
    ogs_list_for_each(&ogs_sbi_self()->nf_instance_list, nf_instance) {
        if (NF_INSTANCE_EXCLUDED_FROM_DISCOVERY(nf_instance))
            continue;

        if (recvmsg->param.nf_type &&
            recvmsg->param.nf_type != nf_instance->nf_type)
            continue;

        if (!recvmsg->param.limit ||
             (recvmsg->param.limit && i < recvmsg->param.limit)) {
            char *str = ogs_msprintf("%s/%s", links->self, nf_instance->id);
            ogs_assert(str);
            OpenAPI_list_add(links->items, str);
        }

        i++;
    }

    ogs_assert(links->self);

    memset(&sendmsg, 0, sizeof(sendmsg));
    sendmsg.links = links;
    sendmsg.http.content_type = (char *)OGS_SBI_CONTENT_3GPPHAL_TYPE;

    response = ogs_sbi_build_response(&sendmsg, OGS_SBI_HTTP_STATUS_OK);
    ogs_assert(response);
    ogs_assert(true == ogs_sbi_server_send_response(stream, response));

    OpenAPI_list_for_each(links->items, node) {
        if (!node->data) continue;
        ogs_free(node->data);
    }
    OpenAPI_list_free(links->items);
    ogs_free(links->self);
    ogs_free(links);

    return true;
}

bool nrf_nnrf_handle_nf_profile_retrieval(
        ogs_sbi_stream_t *stream, ogs_sbi_message_t *recvmsg)
{
    ogs_sbi_message_t sendmsg;
    ogs_sbi_response_t *response = NULL;
    ogs_sbi_nf_instance_t *nf_instance = NULL;

    ogs_assert(stream);
    ogs_assert(recvmsg);

    ogs_assert(recvmsg->h.resource.component[1]);
    nf_instance = ogs_sbi_nf_instance_find(recvmsg->h.resource.component[1]);
    if (!nf_instance) {
        ogs_error("Not found [%s]", recvmsg->h.resource.component[1]);
        ogs_assert(true ==
            ogs_sbi_server_send_error(stream,
                OGS_SBI_HTTP_STATUS_NOT_FOUND,
                recvmsg, "Not found", recvmsg->h.resource.component[1],
                NULL));
        return false;
    }

    memset(&sendmsg, 0, sizeof(sendmsg));

    sendmsg.NFProfile = ogs_nnrf_nfm_build_nf_profile(
            nf_instance, NULL, NULL, true);
    if (!sendmsg.NFProfile) {
        ogs_error("ogs_nnrf_nfm_build_nf_profile() failed");
        return false;
    }

    response = ogs_sbi_build_response(&sendmsg, OGS_SBI_HTTP_STATUS_OK);
    ogs_assert(response);
    ogs_assert(true == ogs_sbi_server_send_response(stream, response));

    ogs_nnrf_nfm_free_nf_profile(sendmsg.NFProfile);

    return true;
}

bool nrf_nnrf_handle_nf_discover(
        ogs_sbi_stream_t *stream, ogs_sbi_message_t *recvmsg)
{
    ogs_sbi_message_t sendmsg;
    ogs_sbi_response_t *response = NULL;
    ogs_sbi_nf_instance_t *nf_instance = NULL;
    ogs_sbi_discovery_option_t *discovery_option = NULL;

    OpenAPI_search_result_t *SearchResult = NULL;
    OpenAPI_nf_profile_t *NFProfile = NULL;
    OpenAPI_lnode_t *node = NULL;
    int i;

    ogs_assert(stream);
    ogs_assert(recvmsg);

    if (!recvmsg->param.target_nf_type) {
        ogs_error("No target-nf-type [%s]", recvmsg->h.uri);
        ogs_assert(true ==
            ogs_sbi_server_send_error(stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                recvmsg, "No target-nf-type", NULL, NULL));
        return false;
    }
    if (!recvmsg->param.requester_nf_type) {
        ogs_error("No requester-nf-type [%s]", recvmsg->h.uri);
        ogs_assert(true ==
            ogs_sbi_server_send_error(stream, OGS_SBI_HTTP_STATUS_BAD_REQUEST,
                recvmsg, "No requester-nf-type", NULL, NULL));
        return false;
    }

    ogs_debug("NF-Discover : Requester[%s] Target[%s]",
            OpenAPI_nf_type_ToString(recvmsg->param.requester_nf_type),
            OpenAPI_nf_type_ToString(recvmsg->param.target_nf_type));

    if (recvmsg->param.discovery_option)
        discovery_option = recvmsg->param.discovery_option;

    if (discovery_option) {
        if (discovery_option->target_nf_instance_id) {
            ogs_debug("target-nf-instance-id[%s]",
                discovery_option->target_nf_instance_id);
        }
        if (discovery_option->requester_nf_instance_id) {
            ogs_debug("requester-nf-instance-id[%s]",
                discovery_option->requester_nf_instance_id);
        }
        if (discovery_option->num_of_service_names) {
            for (i = 0; i < discovery_option->num_of_service_names; i++)
                ogs_debug("[%d] service-names[%s]", i,
                    discovery_option->service_names[i]);
        }
        if (discovery_option->num_of_snssais) {
            for (i = 0; i < discovery_option->num_of_snssais; i++)
                ogs_debug("[%d] snssais[SST:%d SD:0x%x]", i,
                        discovery_option->snssais[i].sst,
                        discovery_option->snssais[i].sd.v);
        }
        if (discovery_option->dnn) {
            ogs_debug("dnn[%s]", discovery_option->dnn);
        }
        if (discovery_option->tai_presence) {
            ogs_debug("tai[PLMN_ID:%06x,TAC:%d]",
                        ogs_plmn_id_hexdump(
                            &discovery_option->tai.plmn_id),
                        discovery_option->tai.tac.v);
        }
        if (discovery_option->guami_presence) {
            ogs_debug("guami[PLMN_ID:%06x,AMF_ID:%x]",
                        ogs_plmn_id_hexdump(
                            &discovery_option->guami.plmn_id),
                        ogs_amf_id_hexdump(
                            &discovery_option->guami.amf_id));
        }
        if (discovery_option->num_of_target_plmn_list) {
            for (i = 0; i < discovery_option->num_of_target_plmn_list; i++)
                ogs_debug("[%d] target-plmn-list[MCC:%03d,MNC:%03d]", i,
                    ogs_plmn_id_mcc(
                        &discovery_option->target_plmn_list[i]),
                    ogs_plmn_id_mnc(
                        &discovery_option->target_plmn_list[i]));
        }
        if (discovery_option->num_of_requester_plmn_list) {
            for (i = 0; i < discovery_option->num_of_requester_plmn_list; i++)
                ogs_debug("[%d] requester-plmn-list[MCC:%03d,MNC:%03d]", i,
                    ogs_plmn_id_mcc(
                        &discovery_option->requester_plmn_list[i]),
                    ogs_plmn_id_mnc(
                        &discovery_option->requester_plmn_list[i]));
        }
        if (discovery_option->hnrf_uri) {
            ogs_debug("hnrf_uri[%s]", discovery_option->hnrf_uri);
        }
        if (discovery_option->requester_features) {
            ogs_debug("requester-features[0x%llx]",
                (long long)discovery_option->requester_features);
        }
    }

    SearchResult = ogs_calloc(1, sizeof(*SearchResult));
    ogs_assert(SearchResult);

    SearchResult->nf_instances = OpenAPI_list_create();
    ogs_assert(SearchResult->nf_instances);

    i = 0;
    ogs_list_for_each(&ogs_sbi_self()->nf_instance_list, nf_instance) {
        if (NF_INSTANCE_EXCLUDED_FROM_DISCOVERY(nf_instance))
            continue;

        if (nf_instance->nf_type != recvmsg->param.target_nf_type)
            continue;

        if (ogs_sbi_nf_instance_is_allowed_nf_type(
                nf_instance, recvmsg->param.requester_nf_type) == false)
            continue;

        if (discovery_option &&
            ogs_sbi_discovery_option_is_matched(
                nf_instance,
                recvmsg->param.requester_nf_type,
                discovery_option) == false)
            continue;

        if (recvmsg->param.limit && i >= recvmsg->param.limit)
            break;

        ogs_info("[%s:%d] NF-Discovered [NF-Type:%s,NF-Status:%s,"
                "IPv4:%d,IPv6:%d,FQDN:%s]", nf_instance->id, i,
                OpenAPI_nf_type_ToString(nf_instance->nf_type),
                OpenAPI_nf_status_ToString(nf_instance->nf_status),
                nf_instance->num_of_ipv4, nf_instance->num_of_ipv6,
                nf_instance->fqdn ? nf_instance->fqdn : "NULL");

        NFProfile = ogs_nnrf_nfm_build_nf_profile(
                nf_instance, NULL, discovery_option,
                discovery_option &&
                OGS_SBI_FEATURES_IS_SET(
                    discovery_option->requester_features,
                    OGS_SBI_NNRF_DISC_SERVICE_MAP) ? true : false);

        if (!NFProfile) {
            ogs_error("No NFProfile");
            continue;
        }

        OpenAPI_list_add(SearchResult->nf_instances, NFProfile);

        i++;
    }

    if (recvmsg->param.limit) SearchResult->num_nf_inst_complete = i;

    memset(&sendmsg, 0, sizeof(sendmsg));

    if (SearchResult->nf_instances->count) {

        /* NF-Instances are Discovered */

        SearchResult->is_validity_period = true;
        SearchResult->validity_period =
            ogs_local_conf()->time.nf_instance.validity_duration;
        ogs_assert(SearchResult->validity_period);

        sendmsg.SearchResult = SearchResult;
        sendmsg.http.cache_control =
            ogs_msprintf("max-age=%d", SearchResult->validity_period);
        ogs_assert(sendmsg.http.cache_control);

        response = ogs_sbi_build_response(&sendmsg, OGS_SBI_HTTP_STATUS_OK);
        ogs_assert(response);
        ogs_assert(true == ogs_sbi_server_send_response(stream, response));

        goto cleanup;

    } else if (discovery_option &&
            discovery_option->num_of_target_plmn_list &&
            discovery_option->num_of_requester_plmn_list) {

        /* No Discovery, Try to find different PLMN */

        bool rc;
        ogs_sbi_nf_instance_t *nf_instance = NULL;
        ogs_sbi_client_t *client = NULL;
        ogs_sbi_request_t *request = NULL;

        nrf_assoc_t *assoc = NULL;

        ogs_list_for_each(&ogs_sbi_self()->nf_instance_list, nf_instance) {
            if (NF_INSTANCE_ID_IS_SELF(nf_instance->id))
                continue;

            if (nf_instance->nf_type != OpenAPI_nf_type_NRF)
                continue;

            if (ogs_sbi_discovery_option_target_plmn_list_is_matched(
                        nf_instance, discovery_option) == false)
                continue;

            /*
             * NRFs in Home PLMN are categorized into those with and without
             * hnrf-uri. Since Open5GS includes hnrf-uri in the Discovery
             * message, NRFs must be differentiated based on the presence or
             * absence of hnrf-uri, so the following match routine is used.
             */
            if (ogs_sbi_discovery_option_hnrf_uri_is_matched(
                        nf_instance, discovery_option) == false)
                continue;

            break;
        }

        if (!nf_instance) {
            nf_instance = ogs_sbi_nf_instance_add();
            ogs_assert(nf_instance);
            ogs_sbi_nf_instance_set_type(nf_instance, OpenAPI_nf_type_NRF);

            /*
             * If nrf_nf_fsm_init() is not executed, nf_instance->sm is NULL.
             *
             * Since nf_instance->sm is NULL, nrf_nf_fsm_final()
             * is not executed later in nrf_context_final().
             */

            memcpy(nf_instance->plmn_id,
                    discovery_option->target_plmn_list,
                    sizeof(nf_instance->plmn_id));
            nf_instance->num_of_plmn_id =
                discovery_option->num_of_target_plmn_list;

            /*
             * NRFs with a Home PLMN can use the target_plmn information
             * to extract the FQDN. However, the standards documentation
             * describes hnrf-uri, so if hnrf-uri is included in discovery,
             * we implement it so that the FQDN of an NRF with a Home PLMN
             * is created using hnrf-uri.
             */
            if (discovery_option->hnrf_uri) {
                OpenAPI_uri_scheme_e scheme = OpenAPI_uri_scheme_NULL;
                char *fqdn = NULL;
                uint16_t fqdn_port = 0;
                ogs_sockaddr_t *addr = NULL, *addr6 = NULL;

                rc = ogs_sbi_getaddr_from_uri(
                        &scheme, &fqdn, &fqdn_port, &addr, &addr6,
                        discovery_option->hnrf_uri);
                if (rc == false || scheme == OpenAPI_uri_scheme_NULL)
                    ogs_error("Invalid URL [%s]", request->h.uri);
                else {
            /*
             * If there is an hnrf-uri, this value creates an nf-instance->fqdn,
             * which in turn creates a client->fqdn from the hnrf-uri.
             */
                    nf_instance->hnrf_uri =
                        ogs_strdup(discovery_option->hnrf_uri);
                    nf_instance->fqdn = ogs_strdup(fqdn);

                    ogs_free(fqdn);
                    ogs_freeaddrinfo(addr);
                    ogs_freeaddrinfo(addr6);
                }
            }

            if (!nf_instance->fqdn) {
                nf_instance->fqdn =
                    ogs_nrf_fqdn_from_plmn_id(nf_instance->plmn_id);
                ogs_assert(nf_instance->fqdn);
            }

            /*
             * At this stage, the client->fqdn is set and this is
             * passed through to the Target-apiRoot to the Home PLMN.
             *
             * As mentioned above, if there is an hnrf-uri, this value creates
             * an nf-instance->fqdn, which in turn creates a client->fqdn
             * from the hnrf-uri.
             */
            ogs_sbi_client_associate(nf_instance);

            ogs_info("New NRF [fqdn:%s, hnrf_uri:%s]",
                    nf_instance->fqdn ? nf_instance->fqdn : "NULL",
                    nf_instance->hnrf_uri ? nf_instance->hnrf_uri : "NULL");

        } else {
            ogs_info("NRF Found [fqdn:%s, hnrf_uri:%s]",
                    nf_instance->fqdn ? nf_instance->fqdn : "NULL",
                    nf_instance->hnrf_uri ? nf_instance->hnrf_uri : "NULL");
        }

        client = NF_INSTANCE_CLIENT(nf_instance);
        ogs_assert(client);

        /*
         * TS29.510
         * 5.3.2.2.3 Service Discovery in a different PLMN
         *
         * Then, steps 1-2 in Figure 5.3.2.2.3-1 are executed,
         * between the NRF in the Serving PLMN and the NRF in the Home PLMN.
         * In this step, the presence of the PLMN ID of the Home NRF
         * in the query parameter of the URI is not required.
         */
        discovery_option->num_of_target_plmn_list = 0;
        ogs_sbi_discovery_option_clear_hnrf_uri(discovery_option);

        assoc = nrf_assoc_add(stream);
        if (!assoc) {
            ogs_error("nrf_assoc_add() failed");
            ogs_assert(true == ogs_sbi_server_send_error(
                    stream, OGS_SBI_HTTP_STATUS_INTERNAL_SERVER_ERROR,
                    recvmsg, "nrf_assoc_add() failed", NULL, NULL));
            goto cleanup;
        }

        request = ogs_nnrf_disc_build_discover(
                    recvmsg->param.target_nf_type,
                    recvmsg->param.requester_nf_type,
                    discovery_option);
        if (!request) {
            ogs_error("ogs_nnrf_disc_build_discover() failed");
            ogs_assert(true == ogs_sbi_server_send_error(
                    stream, OGS_SBI_HTTP_STATUS_INTERNAL_SERVER_ERROR,
                    recvmsg, "ogs_nnrf_disc_build_discover() failed", NULL,
                    NULL));
            nrf_assoc_remove(assoc);
            goto cleanup;
        }

        rc = ogs_sbi_send_request_to_client(
                client, discover_handler, request, assoc);
        if (rc == false) {
            ogs_error("ogs_sbi_send_request_to_client");
            ogs_assert(true == ogs_sbi_server_send_error(
                    stream, OGS_SBI_HTTP_STATUS_INTERNAL_SERVER_ERROR,
                    recvmsg, "ogs_sbi_send_request_to_client() failed", NULL,
                    NULL));
            ogs_sbi_request_free(request);
            nrf_assoc_remove(assoc);
            goto cleanup;
        }

        ogs_sbi_request_free(request);

    } else {

        /* No Discovery */

        sendmsg.SearchResult = SearchResult;

        response = ogs_sbi_build_response(&sendmsg, OGS_SBI_HTTP_STATUS_OK);
        ogs_assert(response);
        ogs_assert(true == ogs_sbi_server_send_response(stream, response));

        goto cleanup;
    }

cleanup:
    OpenAPI_list_for_each(SearchResult->nf_instances, node) {
        NFProfile = node->data;
        if (NFProfile) ogs_nnrf_nfm_free_nf_profile(NFProfile);
    }
    OpenAPI_list_free(SearchResult->nf_instances);

    if (sendmsg.http.cache_control)
        ogs_free(sendmsg.http.cache_control);

    ogs_free(SearchResult);

    return true;
}

static int discover_handler(
        int status, ogs_sbi_response_t *response, void *data)
{
    int rv;
    ogs_sbi_message_t message;

    nrf_assoc_t *assoc = data;
    ogs_sbi_stream_t *stream = NULL;

    ogs_assert(assoc);
    stream = assoc->stream;
    ogs_assert(stream);

    if (status != OGS_OK) {

        ogs_log_message(
                status == OGS_DONE ? OGS_LOG_DEBUG : OGS_LOG_WARN, 0,
                "response_handler() failed [%d]", status);

        ogs_assert(true ==
            ogs_sbi_server_send_error(stream,
                OGS_SBI_HTTP_STATUS_INTERNAL_SERVER_ERROR, NULL,
                "response_handler() failed", NULL, NULL));

        nrf_assoc_remove(assoc);

        return OGS_ERROR;
    }

    ogs_assert(response);

    rv = ogs_sbi_parse_response(&message, response);
    if (rv != OGS_OK) {
        ogs_error("cannot parse HTTP response");
        goto cleanup;
    }

    if (message.res_status != OGS_SBI_HTTP_STATUS_OK) {
        ogs_error("NF-Discover failed [%d]", message.res_status);
        goto cleanup;
    }

    if (!message.SearchResult) {
        ogs_error("No SearchResult");
        goto cleanup;
    }

    handle_nf_discover_search_result(message.SearchResult);

cleanup:
    ogs_expect(true == ogs_sbi_server_send_response(stream, response));
    nrf_assoc_remove(assoc);
    ogs_sbi_message_free(&message);

    return OGS_OK;
}

static void handle_nf_discover_search_result(
        OpenAPI_search_result_t *SearchResult)
{
    OpenAPI_lnode_t *node = NULL;
    ogs_sbi_nf_instance_t *nf_instance = NULL;

    ogs_assert(SearchResult);

    OpenAPI_list_for_each(SearchResult->nf_instances, node) {
        OpenAPI_nf_profile_t *NFProfile = NULL;

        if (!node->data) continue;

        NFProfile = node->data;

        if (!NFProfile) {
            ogs_error("No NFProfile");
            continue;
        }

        if (!NFProfile->nf_instance_id) {
            ogs_error("No NFProfile.NFInstanceId");
            continue;
        }

        if (!NFProfile->nf_type) {
            ogs_error("No NFProfile.NFType");
            continue;
        }

        if (!NFProfile->nf_status) {
            ogs_error("No NFProfile.NFStatus");
            continue;
        }

        nf_instance = ogs_sbi_nf_instance_find(NFProfile->nf_instance_id);
        if (!nf_instance) {
            nf_instance = ogs_sbi_nf_instance_add();
            ogs_assert(nf_instance);

            ogs_sbi_nf_instance_set_id(nf_instance, NFProfile->nf_instance_id);

            /*
             * If nrf_nf_fsm_init() is not executed, nf_instance->sm is NULL.
             *
             * Since nf_instance->sm is NULL, nrf_nf_fsm_final()
             * is not executed later in nrf_context_final().
             */

            ogs_info("[%s] (NF-discover) NF registered [type:%s]",
                    NFProfile->nf_instance_id,
                    OpenAPI_nf_type_ToString(NFProfile->nf_type));
        } else {

            ogs_warn("[%s] (NF-discover) NF has already been added [type:%s]",
                    NFProfile->nf_instance_id,
                    OpenAPI_nf_type_ToString(NFProfile->nf_type));
        }

        if (NF_INSTANCE_ID_IS_OTHERS(nf_instance->id)) {
            ogs_nnrf_nfm_handle_nf_profile(nf_instance, NFProfile);

            ogs_sbi_client_associate(nf_instance);

            switch (nf_instance->nf_type) {
            case OpenAPI_nf_type_SEPP:
                ogs_sbi_self()->sepp_instance = nf_instance;
                break;
            default:
                break;
            }

            ogs_info("[%s] (NF-discover) NF Profile updated [type:%s]",
                        nf_instance->id,
                        OpenAPI_nf_type_ToString(nf_instance->nf_type));
        }
    }
}
