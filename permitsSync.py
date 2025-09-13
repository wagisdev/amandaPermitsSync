#-------------------------------------------------------------------------------
# Name:        Non-LIS MVS Data Updates
# Purpose:
#
# Author:      John Spence
#
# Created:
# Modified:
# Modification Purpose:
#
#
#
#-------------------------------------------------------------------------------


# 888888888888888888888888888888888888888888888888888888888888888888888888888888
# ------------------------------- Configuration --------------------------------
# The initial configuration for the script comes from a single AD SDE connection
# that is set below for the variable db_connection.
# All other configurations are set via the publishing table contained in the
# Carta database.  See notes for dependencies below.
#
# ------------------------------- Dependencies ---------------------------------
# 1) 
#
# 888888888888888888888888888888888888888888888888888888888888888888888888888888

# ------------------------------------------------------------------------------
# DO NOT UPDATE BELOW THIS LINE OR RISK DOOM AND DISPAIR!  Have a nice day!
# ------------------------------------------------------------------------------

# Import Python libraries
import arcpy, datetime, smtplib, os, datetime, base64
from arcgis.gis import GIS
from datetime import timedelta
from datetime import timezone

# Prep path for payloads.
path2appData = '{}'.format(os.getenv('APPDATA'))

# Connection to Source Database where Feature Classes come from.
Source_Data = r'{}\\ESRI\\ArcGISPro\\Favorites\\WebGIS (DBO) Prod.sde'.format(path2appData)

# Target Data
Target_Data = '6e28d11869e14d539f2873a66356f02e'  #ArcGIS Online (Hosted)

# Connection Credentials
portal_Type = 'ArcGIS Online'
portal_URL = 'https://***********.maps.arcgis.com/'
portal_uName = ''
portal_pWord = ''

#-------------------------------------------------------------------------------
#
#
#                                 FC Specific Functions
#
#
#-------------------------------------------------------------------------------

def copy_Rename (Auth_Destination, pub_schema, pub_layerfullname, pub_layerfullname_NEW):

    print ('Begining copy of {}'.format(pub_layerfullname_NEW))

    input_connection = Source_Data + '\\WebGIS.' + pub_schema + '.' + pub_layerfullname
    output_connection = Auth_Destination + '\\GISScratch.' + pub_schema + '.' + pub_layerfullname_NEW

    arcpy.env.workspace = Auth_Destination

    print ('    Copying data to GISScratch!')

    try:
        #Update where your data is going to.  Non-feature dataset.
        arcpy.Delete_management(Auth_Destination + "\\" + pub_layerfullname_NEW)

    except:
        print (arcpy.AddError('Error Messages: {}'.format(arcpy.GetMessages())))

        return

    # Set workspace and keyword
    arcpy.env.workspace = Auth_Destination
    arcpy.env.configKeyword= "Geometry"

    # Copy Over
    try:
        arcpy.Copy_management(input_connection, output_connection)

        print ('    Layer successfully copied to {}'.format(output_connection))

    except:
        print (arcpy.AddError('     **Error Messages: {}'.format(arcpy.GetMessages())))

    return (output_connection)


def preData (Source_Data, Auth_Destination, pub_schema, pub_layerfullname, pub_layerfullname_NEW, projection_SRID):

    print ('\nBegining data prep for {}'.format(pub_layerfullname_NEW))

    input_connection = Source_Data
    output_connection = Auth_Destination + '\\GISScratch.' + pub_schema + '.' + pub_layerfullname_NEW
    outputMemory = r'memory\{}'.format(pub_layerfullname_NEW)

    out_coordinate_system = arcpy.SpatialReference(projection_SRID)

    try:
        arcpy.Project_management(input_connection, output_connection, out_coordinate_system)
        try:
            print ('    Adding GlobalID to: {0}'.format(pub_layerfullname_NEW))
            arcpy.AddGlobalIDs_management(pub_layerfullname_NEW)
            print ('    Pushing data to in-memory!!!')
            arcpy.CopyFeatures_management(output_connection, outputMemory)
        except Exception as error_alteralias:
            print ('    Status:  ERROR!')
            print (error_alteralias.args[0])
    except Exception as error_project_layer:
        print ('    Status:  Failure!')
        print(error_project_layer.args[0])

    try:
        print ('    Cleaning up!')
        arcpy.Delete_management(Auth_Destination + "\\" + pub_layerfullname)
    except:
        print (arcpy.AddError('Error Messages: {}'.format(arcpy.GetMessages())))

    print ('    Finished {}\n'.format(pub_layerfullname_NEW))

    return (outputMemory)


def sendDataDB (Source_Data, Auth_Destination, pub_schema, pub_layerfullname):

    print ('Sending {}'.format(pub_layerfullname))

    input_connection = Source_Data
    output_connection = Auth_Destination + '\\Carta.' + pub_schema + '.' + pub_layerfullname


    print ('    Step 1:  Delete Data....')

    arcpy.management.TruncateTable(output_connection)

    print ('        Complete!')

    print ('    Step 2:  Loading data....')

    print ('        Target:  [{}].[{}]'.format(pub_schema, pub_layerfullname))

    try:
        arcpy.Append_management(input_connection, output_connection, "NO_TEST",
            r'PERMITNUMBER "PERMITNUMBER" true true false 11 Text 0 0,First,#,{}' +
            ',PERMITNUMBER,0,11;PERMITTYPE "PERMITTYPE" true true false 4 Text 0 0,First,#,{}' +
            ',PERMITTYPE,0,4;PROPERTYRSN "PROPERTYRSN" true true false 0 Double 0 0,First,#,{}' +
            ',PROPERTYRSN,-1,-1;SITEFRONTNBR "SITEFRONTNBR" true true false 20 Text 0 0,First,#,{}' +
            ',SITEFRONTNBR,0,20;SITEPREDIRECTION "SITEPREDIRECTION" true true false 2 Text 0 0,First,#,{}' +
            ',SITEPREDIRECTION,0,2;SITESTREETNAME "SITESTREETNAME" true true false 4000 Text 0 0,First,#,{}' +
            ',SITESTREETNAME,0,4000;SITEUNITNUMBER "SITEUNITNUMBER" true true false 15 Text 0 0,First,#,{}' +
            ',SITEUNITNUMBER,0,15;STATUSCODE "STATUSCODE" true true false 0 Double 0 0,First,#,{}' +
            ',STATUSCODE,-1,-1;PERMITSTATUS "PERMITSTATUS" true true false 80 Text 0 0,First,#,{}' +
            ',PERMITSTATUS,0,80;SITEPARCELNUMBER "SITEPARCELNUMBER" true true false 50 Text 0 0,First,#,{}' +
            ',SITEPARCELNUMBER,0,50;FolderRSN "FolderRSN" true true false 12 Text 0 0,First,#,{}' +
            ',FolderRSN,0,12;FOLDERYEAR "FOLDERYEAR" true true false 2 Text 0 0,First,#,{}' +
            ',FOLDERYEAR,0,2;FOLDERSEQUENCE "FOLDERSEQUENCE" true true false 8 Text 0 0,First,#,{}' +
            ',FOLDERSEQUENCE,0,8;PERMITTYPEDESC "PERMITTYPEDESC" true true false 80 Text 0 0,First,#,{}' +
            ',PERMITTYPEDESC,0,80;PROJECTNAME "PROJECTNAME" true true false 80 Text 0 0,First,#,{}' +
            ',PROJECTNAME,0,80;PROJECTDESCRIPTION "PROJECTDESCRIPTION" true true false 4000 Text 0 0,First,#,{}' +
            ',PROJECTDESCRIPTION,0,4000;APPLIEDDATE "APPLIEDDATE" true true false 8 Date 0 0,First,#,{}' +
            ',APPLIEDDATE,-1,-1;ISSUEDDATE "ISSUEDDATE" true true false 8 Date 0 0,First,#,{}' +
            ',ISSUEDDATE,-1,-1;FINALEDDATE "FINALEDDATE" true true false 8 Date 0 0,First,#,{}' +
            ',FINALEDDATE,-1,-1;EXPIREDATE "EXPIREDATE" true true false 8 Date 0 0,First,#,{}' +
            ',EXPIREDATE,-1,-1;ASSIGNEDPLANNER "ASSIGNEDPLANNER" true true false 2 Text 0 0,First,#,{}' +
            ',ASSIGNEDPLANNER,0,2;PERMITPARENT "PERMITPARENT" true true false 0 Double 0 0,First,#,{}' +
            ',PERMITPARENT,-1,-1;CONDITIONS "CONDITIONS" true true false 4000 Text 0 0,First,#,{}' +
            ',CONDITIONS,0,4000;BUILDINGDEPARTMENTVALUE "BUILDINGDEPARTMENTVALUE" true true false 0 Double 0 0,First,#,{}' +
            ',BUILDINGDEPARTMENTVALUE,-1,-1;APPLICATIONID "APPLICATIONID" true true false 0 Double 0 0,First,#,{}' +
            ',APPLICATIONID,-1,-1;LISID "LISID" true true false 128 Text 0 0,First,#,{}' +
            ',LISID,0,128;GlobalID "GlobalID" false false true 38 GlobalID 0 0,First,#,{}' +
            ',GlobalID,-1,-1'.format(input_connection), '', '')

    except Exception as err:
        print ('{}'.format(err))

    recordsSent = arcpy.GetCount_management(output_connection)

    print ('    Step 3:  Cleaning up archived data....')

    deleteTime = datetime.datetime.now(timezone.utc)
    deleteTime = deleteTime - timedelta(days=2)
    deleteTime = deleteTime.strftime('%m/%d/%Y %I:%M:%S %p')

    #deleteTime = '01/01/1970 12:00:00 AM'

    print ('    --- Trim Archive History window cutoff:  {}'.format(deleteTime))

    try:
        arcpy.TrimArchiveHistory_management(output_connection, 'DELETE', deleteTime)
    except Exception as err:
        print ('    Trim error {}'.format(err))

    print ('        Complete!\n')

    return (recordsSent)

def sendDataPortal (Source_Data, pub_schema, pub_layerfullname):

    print ('Sending {}'.format(pub_layerfullname))

    input_connection = Source_Data
    recordsSent = arcpy.GetCount_management(input_connection)
    portal_pWord = portal_pWord.b64decode()
    gis = GIS('{}'.format(portal_URL), '{}'.format(portal_uName), '{}'.format(portal_pWord))
    output_connection = gis.content.get('{}'.format(Target_Data))
    targetUpdate = output_connection.layers[0]
    targetURL = targetUpdate.url

    print ('    Step 1:  Delete Data....')

    targetUpdate.manager.truncate()

    print ('        Complete!')

    print ('    Step 2:  Loading data....')

    print ('        Target:  {}'.format(targetUpdate.properties.name))

    try:
        arcpy.Append_management(input_connection, targetURL, "NO_TEST",
            r'PERMITNUMBER "PERMITNUMBER" true true false 11 Text 0 0,First,#,{}' +
            ',PERMITNUMBER,0,11;PERMITTYPE "PERMITTYPE" true true false 4 Text 0 0,First,#,{}' +
            ',PERMITTYPE,0,4;PROPERTYRSN "PROPERTYRSN" true true false 0 Double 0 0,First,#,{}' +
            ',PROPERTYRSN,-1,-1;SITEFRONTNBR "SITEFRONTNBR" true true false 20 Text 0 0,First,#,{}' +
            ',SITEFRONTNBR,0,20;SITEPREDIRECTION "SITEPREDIRECTION" true true false 2 Text 0 0,First,#,{}' +
            ',SITEPREDIRECTION,0,2;SITESTREETNAME "SITESTREETNAME" true true false 4000 Text 0 0,First,#,{}' +
            ',SITESTREETNAME,0,4000;SITEUNITNUMBER "SITEUNITNUMBER" true true false 15 Text 0 0,First,#,{}' +
            ',SITEUNITNUMBER,0,15;STATUSCODE "STATUSCODE" true true false 0 Double 0 0,First,#,{}' +
            ',STATUSCODE,-1,-1;PERMITSTATUS "PERMITSTATUS" true true false 80 Text 0 0,First,#,{}' +
            ',PERMITSTATUS,0,80;SITEPARCELNUMBER "SITEPARCELNUMBER" true true false 50 Text 0 0,First,#,{}' +
            ',SITEPARCELNUMBER,0,50;FolderRSN "FolderRSN" true true false 12 Text 0 0,First,#,{}' +
            ',FolderRSN,0,12;FOLDERYEAR "FOLDERYEAR" true true false 2 Text 0 0,First,#,{}' +
            ',FOLDERYEAR,0,2;FOLDERSEQUENCE "FOLDERSEQUENCE" true true false 8 Text 0 0,First,#,{}' +
            ',FOLDERSEQUENCE,0,8;PERMITTYPEDESC "PERMITTYPEDESC" true true false 80 Text 0 0,First,#,{}' +
            ',PERMITTYPEDESC,0,80;PROJECTNAME "PROJECTNAME" true true false 80 Text 0 0,First,#,{}' +
            ',PROJECTNAME,0,80;PROJECTDESCRIPTION "PROJECTDESCRIPTION" true true false 4000 Text 0 0,First,#,{}' +
            ',PROJECTDESCRIPTION,0,4000;APPLIEDDATE "APPLIEDDATE" true true false 8 Date 0 0,First,#,{}' +
            ',APPLIEDDATE,-1,-1;ISSUEDDATE "ISSUEDDATE" true true false 8 Date 0 0,First,#,{}' +
            ',ISSUEDDATE,-1,-1;FINALEDDATE "FINALEDDATE" true true false 8 Date 0 0,First,#,{}' +
            ',FINALEDDATE,-1,-1;EXPIREDATE "EXPIREDATE" true true false 8 Date 0 0,First,#,{}' +
            ',EXPIREDATE,-1,-1;ASSIGNEDPLANNER "ASSIGNEDPLANNER" true true false 2 Text 0 0,First,#,{}' +
            ',ASSIGNEDPLANNER,0,2;PERMITPARENT "PERMITPARENT" true true false 0 Double 0 0,First,#,{}' +
            ',PERMITPARENT,-1,-1;CONDITIONS "CONDITIONS" true true false 4000 Text 0 0,First,#,{}' +
            ',CONDITIONS,0,4000;BUILDINGDEPARTMENTVALUE "BUILDINGDEPARTMENTVALUE" true true false 0 Double 0 0,First,#,{}' +
            ',BUILDINGDEPARTMENTVALUE,-1,-1;APPLICATIONID "APPLICATIONID" true true false 0 Double 0 0,First,#,{}' +
            ',APPLICATIONID,-1,-1;LISID "LISID" true true false 128 Text 0 0,First,#,{}' +
            ',LISID,0,128;GlobalID "GlobalID" false false true 38 GlobalID 0 0,First,#,{}' +
            ',GlobalID,-1,-1'.format(input_connection), '', '')

    except Exception as err:
        print ('{}'.format(err))

    print ('        Complete!\n')

    return (recordsSent)

def sendMessage (totalRecords, startDT, finishDT):

    # Send confirmation of rebuild to
    email_target = 'jspence@bellevuewa.gov'

    # Configure the e-mail server and other info here.
    mail_server = 'smtprelay.bellevuewa.gov'
    mail_from = 'COB GIS Enterprise Message<noreply@bellevuewa.gov>'

    mail_priority = '5'
    mail_subject = 'Success:  {} Permits Sync Complete'.format(xferMethod)
    mail_msg = 'The latest permits have been staged and are ready in {}.\nStart: {}\nEnd: {}\n\n[SYSTEM AUTO GENERATED MESSAGE]'.format(xferMethod, startDT, finishDT)
    #mail_msg = 'Test cycle completed.  {} records sent.\nStart: {}\nEnd: {}\n\n[SYSTEM AUTO GENERATED MESSAGE]'.format(totalRecords, startDT, finishDT)

    # Set SMTP Server and configuration of message.
    server = smtplib.SMTP(mail_server)
    email_target = email_target
    mail_priority = mail_priority
    mail_subject =  mail_subject
    mail_msg =  mail_msg

    # Build package.
    send_mail = 'To: {}\nFrom: {}\nX-Priority: {}\nSubject: {}\n\n{}'.format(email_target, mail_from, mail_priority, mail_subject, mail_msg)

    # Send mail.
    server.sendmail(mail_from, email_target, send_mail)

    # Close connection to mail server.
    server.quit()

    return


#-------------------------------------------------------------------------------
#
#
#                                 MAIN SCRIPT
#
#
#-------------------------------------------------------------------------------

# Turn off history
arcpy.SetLogHistory(False)
arcpy.env.overwriteOutput = True

# MVSPermits
Auth_Destination = r'{}\\ESRI\\ArcGISPro\\Favorites\\GISScratch (DSD) Prod.sde'.format(path2appData)
pub_schema = 'DSD'
pub_layerfullname =  'View_Spatial_Permits'
pub_layerfullname_NEW = 'MVSPermits_Temp'
output_connection = copy_Rename (Auth_Destination, pub_schema, pub_layerfullname, pub_layerfullname_NEW)

# Data Prep
pub_schema = 'DSD'
Source_Data = output_connection
Auth_Destination = r'{}\\ESRI\\ArcGISPro\\Favorites\\GISScratch (DSD) Prod.sde'.format(path2appData)
pub_layerfullname =  'MVSPermits_Temp'
pub_layerfullname_NEW = 'MVSPermits'
projection_SRID = 6597
Source_Data = preData (Source_Data, Auth_Destination, pub_schema, pub_layerfullname, pub_layerfullname_NEW, projection_SRID)

# Send the data
pub_schema = 'DSD'
pub_layerfullname =  'MVSPermits'

# Get starting date/time
startDT = datetime.datetime.now()
print ('    Started:  {}'.format(startDT))
Auth_Destination = r'{}\\ESRI\\ArcGISPro\\Favorites\\Carta (DSD) Prod.sde'.format(path2appData)
totalRecords = sendDataDB (Source_Data, Auth_Destination, pub_schema, pub_layerfullname)
finishDT = datetime.datetime.now()
print ('    Completed:  {}'.format(finishDT))
print ('\n\n')
xferMethod = 'Carta'
sendMessage (totalRecords, startDT, finishDT)

# Get starting date/time
startDT = datetime.datetime.now()
print ('    Started:  {}'.format(startDT))
totalRecords = sendDataPortal (Source_Data, pub_schema, pub_layerfullname)
finishDT = datetime.datetime.now()
print ('    Completed:  {}'.format(finishDT))
print ('\n\n')
xferMethod = 'AGOL'
sendMessage (totalRecords, startDT, finishDT)

print ('Finished my work!')
