targetScope = 'resourceGroup'

@description('Globally unique PostgreSQL server name.')
param serverName string
param location string = resourceGroup().location
param adminLogin string = 'propertyopsadmin'
@secure()
param adminPassword string

@description('Existing delegated PostgreSQL subnet resource ID.')
param delegatedSubnetId string
@description('Existing private DNS zone resource ID linked to the virtual network.')
param privateDnsZoneId string

resource postgres 'Microsoft.DBforPostgreSQL/flexibleServers@2023-12-01-preview' = {
  name: serverName
  location: location
  sku: {
    name: 'Standard_B1ms'
    tier: 'Burstable'
  }
  properties: {
    version: '16'
    administratorLogin: adminLogin
    administratorLoginPassword: adminPassword
    storage: {
      storageSizeGB: 32
    }
    backup: {
      backupRetentionDays: 7
      geoRedundantBackup: 'Disabled'
    }
    highAvailability: {
      mode: 'Disabled'
    }
    network: {
      delegatedSubnetResourceId: delegatedSubnetId
      privateDnsZoneArmResourceId: privateDnsZoneId
      publicNetworkAccess: 'Disabled'
    }
  }
}
resource database 'Microsoft.DBforPostgreSQL/flexibleServers/databases@2023-12-01-preview' = {
  parent: postgres
  name: 'propertyops'
  properties: {
    charset: 'UTF8'
    collation: 'en_US.utf8'
  }
}
output databaseHost string = postgres.properties.fullyQualifiedDomainName
