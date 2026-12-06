// Hedera's test network: the watcher's account, its message log, and one swap.
//
// Owns
//   Every call that touches Hedera. Nothing else in this repository does.
//
// What is used
//   Consensus Service   a topic the watcher writes its record, its decision and its action to
//   Token Service       associating the payout token with the watcher's account
//   Smart contracts     SaucerSwap V2's router and quoter on testnet
//   Mirror node         a read-only quote, with no key and no fee
//
// Units
//   HBAR is counted in tinybar, 10^8 to one HBAR. SAUCE, the payout token here, has 6 decimals.
//
// The account comes from .env at the top of the repository (HEDERA_ACCOUNT_ID and
// HEDERA_PRIVATE_KEY). That file is never committed.
import { fileURLToPath } from "node:url";
import dotenv from "dotenv";
import { AccountId, Client, ContractExecuteTransaction, ContractId, Hbar, HbarUnit, PrivateKey,
  TokenAssociateTransaction, TokenId, TopicCreateTransaction, TopicId, TopicMessageSubmitTransaction }
  // The SDK's browser build, on purpose: it reaches Hedera's nodes over HTTPS on port 443. The
  // default build uses port 50211, which many networks block (ours did).
  from "./node_modules/@hiero-ledger/sdk/lib/browser.js";
import { ethers } from "ethers";

dotenv.config({ path: fileURLToPath(new URL("../.env", import.meta.url)), quiet: true });

// SaucerSwap's testnet contracts and the two tokens of the pool used, from its developer docs.
export const NET = {
  mirror: "https://testnet.mirrornode.hedera.com",
  router: "0.0.1414040", quoter: "0.0.1390002",
  whbar: "0.0.15058", sauce: "0.0.1183558", fee: 3000,
  sauceDecimals: 6,
};
export const TINYBAR = 100_000_000n;
export const link = {
  tx: (id) => `https://hashscan.io/testnet/transaction/${id}`,
  topic: (id) => `https://hashscan.io/testnet/topic/${id}`,
  account: (id) => `https://hashscan.io/testnet/account/${id}`,
};

function need(name) {
  const value = process.env[name];
  if (!value) throw new Error(`${name} is not set. Put it in .env at the top of the repository.`);
  return value;
}

// The watcher's account: its id, a client that signs as it, and its address on the EVM side.
// The key may be DER text (either kind of key) or a bare ECDSA key in hex. The address is read
// from the mirror node, so it is right for either kind.
export async function account() {
  const text = need("HEDERA_PRIVATE_KEY");
  const key = text.startsWith("30") ? PrivateKey.fromStringDer(text) : PrivateKey.fromStringECDSA(text);
  const id = AccountId.fromString(need("HEDERA_ACCOUNT_ID"));
  const reply = await fetch(`${NET.mirror}/api/v1/accounts/${id}`);
  if (!reply.ok) throw new Error(`the mirror node does not know account ${id}: ${reply.status}`);
  return { id: id.toString(), client: Client.forTestnet().setOperator(id, key), evm: (await reply.json()).evm_address };
}

// Read from the mirror node, which runs a few seconds behind the network.
export async function hbarBalance(me) {
  const reply = await fetch(`${NET.mirror}/api/v1/accounts/${me.id}`);
  if (!reply.ok) throw new Error(`the balance could not be read: ${reply.status}`);
  return BigInt((await reply.json()).balance.balance);
}

// ---- the message log
export async function createTopic(me, memo) {
  const sent = await new TopicCreateTransaction().setTopicMemo(memo).execute(me.client);
  return (await sent.getReceipt(me.client)).topicId.toString();
}

// Write one JSON message. Long ones are split into chunks by the SDK.
export async function say(me, topic, message) {
  const sent = await new TopicMessageSubmitTransaction().setTopicId(TopicId.fromString(topic)).setMessage(JSON.stringify(message)).execute(me.client);
  const receipt = await sent.getReceipt(me.client);
  return { tx: sent.transactionId.toString(), sequence: receipt.topicSequenceNumber?.toString() ?? null };
}

// ---- the swap: HBAR for the payout token, on SaucerSwap V2
const ROUTER = new ethers.Interface([
  "function exactInput((bytes path,address recipient,uint256 deadline,uint256 amountIn,uint256 amountOutMinimum) params) payable returns (uint256 amountOut)",
  "function refundETH() payable",
  "function multicall(bytes[] data) payable returns (bytes[] results)",
]);
const QUOTER = new ethers.Interface([
  "function quoteExactInput(bytes path, uint256 amountIn) returns (uint256 amountOut, uint160[] sqrtPriceX96AfterList, uint32[] initializedTicksCrossedList, uint256 gasEstimate)",
]);
const evm = (id) => `0x${TokenId.fromString(id).toEvmAddress()}`;
// Wrapped HBAR stands in for HBAR on the way in.
const PATH = ethers.solidityPacked(["address", "uint24", "address"], [evm(NET.whbar), NET.fee, evm(NET.sauce)]);

// How much of the payout token this much HBAR would buy now. Read-only: no key, no fee.
export async function quote(tinybar) {
  const data = QUOTER.encodeFunctionData("quoteExactInput", [PATH, tinybar]);
  const reply = await fetch(`${NET.mirror}/api/v1/contracts/call`, {
    method: "POST", headers: { "content-type": "application/json" },
    body: JSON.stringify({ block: "latest", data, to: `0x${ContractId.fromString(NET.quoter).toEvmAddress()}` }),
  });
  if (!reply.ok) throw new Error(`the quote failed: ${reply.status} ${await reply.text()}`);
  return QUOTER.decodeFunctionResult("quoteExactInput", (await reply.json()).result)[0];
}

// An account must accept a token before it can hold it. True if this call did it, false if it already had.
export async function associate(me, token) {
  try {
    const sent = await new TokenAssociateTransaction().setAccountId(me.id).setTokenIds([TokenId.fromString(token)]).execute(me.client);
    await sent.getReceipt(me.client);
    return true;
  } catch (err) {
    if (String(err).includes("TOKEN_ALREADY_ASSOCIATED_TO_ACCOUNT")) return false;
    throw err;
  }
}

// Swap exactly this much HBAR, refusing to take less than `least` of the payout token.
export async function swap(me, tinybar, least) {
  const trade = ROUTER.encodeFunctionData("exactInput", [{
    path: PATH, recipient: me.evm, deadline: BigInt(Math.floor(Date.now() / 1000) + 300), amountIn: tinybar, amountOutMinimum: least,
  }]);
  const calldata = ROUTER.encodeFunctionData("multicall", [[trade, ROUTER.encodeFunctionData("refundETH")]]);
  const sent = await new ContractExecuteTransaction()
    .setContractId(ContractId.fromString(NET.router)).setGas(1_000_000)
    .setPayableAmount(Hbar.from(tinybar.toString(), HbarUnit.Tinybar))
    .setFunctionParameters(ethers.getBytes(calldata)).execute(me.client);
  await sent.getReceipt(me.client);
  return sent.transactionId.toString();
}
