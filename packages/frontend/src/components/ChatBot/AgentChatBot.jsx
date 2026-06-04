import { useState } from 'react';
import { BsFillChatFill } from "react-icons/bs";
import BaseChatBot from './BaseChatBot';

function AgentChatBot() {
  const [chatVisible, setChatVisible] = useState(false);

  return (
    <BaseChatBot
      apiMode="v1"
      showV1SessionControls
      title="Chat OhMyCard (Agente)"
      initialMessage="Hola 👋 gracias por a OhMyCard. Con gusto puedo brindarte información sobre nuestros productos. ¿Qué te interesa conocer? - GiftCard multimarca - GiftCard para mi negocio (marca propia) - Sistema de lealtad (acumulación de puntos) - Solo información general"
      isVisible={chatVisible}
      onToggleVisibility={() => setChatVisible(!chatVisible)}
      buttonIcon={<BsFillChatFill size={35} color="white" />}
      placeholder="Escribe tu mensaje..."
      sendButtonLabel="Enviar"
    />
  );
}

export default AgentChatBot;
