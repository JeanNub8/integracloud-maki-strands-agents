import { get, post } from 'aws-amplify/api';

const apiName = 'baseURI';

const getSession = () => {
  return localStorage.getItem('sessionid');
};

const buildAuth = () => {
  return {};
};

export const postAPI = async (method, data) => {
    console.log('METHOD:', method)
    try {
      const restOp = post({
        apiName: apiName,
        path: `${method}?session=${getSession()}`,
        options: {
          headers: buildAuth(),
          body: JSON.stringify(data)
        }
      })
      const res = await restOp.response
      return await res.body.json()
    }
    catch (err) {
      console.log(method, ' failed: ', err)
    }
  }

  export const getAPI = async (method) => {
    console.log('METHOD:', method)
    try {
      const restOp = get({
        apiName: apiName,
        path: method,
        options: {
          headers: buildAuth()
        }
      })
      const res = await restOp.response
      return await res.body.json()
    }
    catch (err) {
      console.log(method, ' failed: ', err)
    }
  }