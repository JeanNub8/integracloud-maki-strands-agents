import { View, Flex, Link as AmplifyLink } from '@aws-amplify/ui-react';
import { Link } from 'react-router-dom';

function Navbar() {
  return (
    <View>
      <Flex margin={'1em'} height="2em">
        <Flex flex={1} justifyContent={'flex-start'} alignItems={'center'}>
          <AmplifyLink as={Link} to="/" color={'white'} style={{ fontWeight: 'bold' }}>
            OhMyCard
          </AmplifyLink>
        </Flex>
        <Flex flex={1} justifyContent={'center'} alignItems={'center'} gap={'2em'}>
          <AmplifyLink as={Link} to="/" color={'white'} style={{ fontWeight: 'bold' }}>Chat</AmplifyLink>
        </Flex>
        <Flex flex={1} />
      </Flex>
    </View>
  );
}

export default Navbar;
