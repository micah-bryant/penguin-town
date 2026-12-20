import { readCode, writeCode } from "./code"

/** One side of a connection between two devices on the same Wi-Fi. */
export interface Side {
  connection: RTCPeerConnection
  /** Carries messages both ways once it opens. */
  channel: RTCDataChannel
  /** What the other device needs to know. */
  code: string
}

function open() {
  // No servers: the devices only look for each other on their own network.
  const connection = new RTCPeerConnection({ iceServers: [] })
  return { connection, channel: connection.createDataChannel("frosty-four", { negotiated: true, id: 0 }) }
}

/** Waits until the browser knows its own addresses, which have to be in the code. */
async function describe(connection: RTCPeerConnection): Promise<string> {
  await connection.setLocalDescription()
  await new Promise<void>((resolve) => {
    const check = () => {
      if (connection.iceGatheringState === "complete") resolve()
    }
    connection.addEventListener("icegatheringstatechange", check)
    check()
  })
  return writeCode(connection.localDescription!.sdp)
}

/** Starts a connection. Its code is the invitation, and `accept` takes the reply. */
export async function invite(): Promise<Side & { accept(reply: string): Promise<void> }> {
  const { connection, channel } = open()
  const code = await describe(connection)
  const accept = (reply: string) => connection.setRemoteDescription(readCode(reply, "answer"))
  return { connection, channel, code, accept }
}

/** Answers an invitation. Its code is the reply. */
export async function join(invitation: string): Promise<Side> {
  const description = readCode(invitation, "offer")
  const { connection, channel } = open()
  await connection.setRemoteDescription(description)
  return { connection, channel, code: await describe(connection) }
}
