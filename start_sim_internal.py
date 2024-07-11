from air_sdk import AirApi

user = 'berkink@nvidia.com'
api_token = 'OTBjOTk1ODktZWMzNi00NDM0LTllOTUtNWUzMjgzZjkxY2M0'
AIR_URL_PATH = 'https://air-inside.nvidia.com/api/'

dot_file_path = 'test-bcm.dot'
org_id = '7c8c6acf-dff6-4a8b-aa50-6d85e0abd471'

air = AirApi(api_url=AIR_URL_PATH, username=user, password=api_token,)
air.client.default_read_timeout = 240
#org = air.organizations.create(name=org_name, members=[{'username': f'{user}', 'roles': ['Organization Admin']}])

simulation = air.simulations.create(topology_data=dot_file_path, organization=org_id)
simulation.start()