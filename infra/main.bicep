targetScope = 'resourceGroup'

@description('Short lowercase alphanumeric globally unique suffix, 6–12 characters.')
@minLength(6)
@maxLength(12)
param suffix string
param location string = resourceGroup().location
@description('Prebuilt public or authorized OCI image. Pin to an immutable digest.')
param image string
param tenantId string
param apiClientId string
@description('Existing subnet delegated to Microsoft.App/environments.')
param appSubnetId string
@secure()
@description('SQLAlchemy PostgreSQL URL with TLS required. Use a dedicated least-privilege database account.')
param databaseUrl string
@description('Keep ingress internal for the API-only pilot. Public access requires further security review.')
param externalIngress bool = false

resource logs 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: 'propertyops-${suffix}-logs'
  location: location
  properties: {
    sku: {
      name: 'PerGB2018'
    }
    retentionInDays: 30
  }
}
resource environment 'Microsoft.App/managedEnvironments@2024-03-01' = {
  name: 'propertyops-${suffix}-env'
  location: location
  properties: {
    vnetConfiguration: {
      infrastructureSubnetId: appSubnetId
      internal: true
    }
    workloadProfiles: [
      {
        name: 'Consumption'
        workloadProfileType: 'Consumption'
      }
    ]
    appLogsConfiguration: {
      destination: 'log-analytics'
      logAnalyticsConfiguration: {
        customerId: logs.properties.customerId
        sharedKey: logs.listKeys().primarySharedKey
      }
    }
  }
}
resource app 'Microsoft.App/containerApps@2024-03-01' = {
  name: 'propertyops-${suffix}'
  location: location
  properties: {
    managedEnvironmentId: environment.id
    workloadProfileName: 'Consumption'
    configuration: {
      activeRevisionsMode: 'Single'
      secrets: [
        {
          name: 'database-url'
          value: databaseUrl
        }
      ]
      ingress: {
        external: externalIngress
        targetPort: 8000
        allowInsecure: false
        transport: 'auto'
      }
    }
    template: {
      containers: [
        {
          name: 'api'
          image: image
          resources: {
            cpu: json('0.5')
            memory: '1Gi'
          }
          env: [
            {
              name: 'DATABASE_URL'
              secretRef: 'database-url'
            }
            {
              name: 'PROPERTYOPS_AUTH_MODE'
              value: 'entra'
            }
            {
              name: 'ENTRA_TENANT_ID'
              value: tenantId
            }
            {
              name: 'ENTRA_API_CLIENT_ID'
              value: apiClientId
            }
          ]
          probes: [
            {
              type: 'Liveness'
              httpGet: {
                path: '/livez'
                port: 8000
              }
              initialDelaySeconds: 15
              periodSeconds: 30
            }
            {
              type: 'Readiness'
              httpGet: {
                path: '/api/health'
                port: 8000
              }
              initialDelaySeconds: 10
              periodSeconds: 15
            }
          ]
        }
      ]
      scale: {
        minReplicas: 0
        maxReplicas: 2
      }
    }
  }
}
output apiFqdn string = app.properties.configuration.ingress.fqdn
output environmentName string = environment.name
